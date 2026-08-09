"""
SiteX — Security Scanner
Checks security headers, SSL/TLS, cookies, CORS, and server exposure.
"""

import httpx
import ssl
import socket
from datetime import datetime, timezone
from urllib.parse import urlparse
from typing import Any


# Security headers to check and their descriptions
SECURITY_HEADERS = {
    "Content-Security-Policy": {
        "description": "Controls which resources the browser is allowed to load",
        "severity": "critical",
        "risk": "XSS attacks can inject malicious scripts without CSP protection",
    },
    "Strict-Transport-Security": {
        "description": "Forces HTTPS connections for the specified duration",
        "severity": "critical",
        "risk": "Man-in-the-middle attacks possible without HSTS",
    },
    "X-Frame-Options": {
        "description": "Prevents clickjacking by controlling iframe embedding",
        "severity": "high",
        "risk": "Clickjacking attacks can trick users into clicking hidden elements",
    },
    "X-Content-Type-Options": {
        "description": "Prevents MIME-type sniffing attacks",
        "severity": "high",
        "risk": "Browser may execute files as unexpected content types",
    },
    "Referrer-Policy": {
        "description": "Controls how much referrer information is sent with requests",
        "severity": "medium",
        "risk": "Sensitive URL parameters may leak to external sites",
    },
    "Permissions-Policy": {
        "description": "Controls which browser features the page can use",
        "severity": "medium",
        "risk": "Embedded content may access camera, microphone, or geolocation",
    },
    "X-XSS-Protection": {
        "description": "Legacy XSS filter (deprecated but still checked by some scanners)",
        "severity": "low",
        "risk": "Minimal — modern browsers rely on CSP instead",
    },
    "X-DNS-Prefetch-Control": {
        "description": "Controls DNS prefetching behavior",
        "severity": "low",
        "risk": "DNS prefetching may leak which links user is hovering over",
    },
    "Cross-Origin-Opener-Policy": {
        "description": "Isolates browsing context from cross-origin documents",
        "severity": "medium",
        "risk": "Cross-origin documents may access window references",
    },
    "Cross-Origin-Resource-Policy": {
        "description": "Controls which origins can load this resource",
        "severity": "medium",
        "risk": "Resources may be loaded by unauthorized cross-origin pages",
    },
    "Cross-Origin-Embedder-Policy": {
        "description": "Controls cross-origin resource loading for advanced isolation",
        "severity": "low",
        "risk": "Required for SharedArrayBuffer and other advanced features",
    },
    "Cache-Control": {
        "description": "Controls caching behavior for sensitive pages",
        "severity": "medium",
        "risk": "Sensitive pages may be cached and accessible to other users",
    },
}


async def scan_security(url: str, user_agent: str) -> dict[str, Any]:
    """
    Run the full security scan on a URL.
    Returns structured security findings.
    """
    results = {
        "headers": {},
        "ssl": {},
        "cookies": [],
        "cors": {},
        "server_exposure": {},
        "summary": {
            "total_headers_checked": len(SECURITY_HEADERS),
            "headers_present": 0,
            "headers_missing": 0,
            "critical_missing": 0,
            "high_missing": 0,
        },
    }

    try:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=20.0,
            verify=True,
            http2=True,
        ) as client:
            response = await client.get(
                url, headers={"User-Agent": user_agent}
            )

            # 1. Check security headers
            results["headers"] = _check_headers(response)

            # 2. Check cookies
            results["cookies"] = _check_cookies(response)

            # 3. Check CORS
            results["cors"] = await _check_cors(client, url, user_agent)

            # 4. Check server exposure
            results["server_exposure"] = _check_server_exposure(response)

        # 5. Check SSL/TLS (separate because it uses raw sockets)
        parsed = urlparse(url)
        if parsed.scheme == "https":
            results["ssl"] = _check_ssl(parsed.hostname)
        else:
            results["ssl"] = {
                "status": "not_https",
                "message": "Site is not using HTTPS",
                "severity": "critical",
            }

        # Calculate summary
        for header_name, header_data in results["headers"].items():
            if header_data["present"]:
                results["summary"]["headers_present"] += 1
            else:
                results["summary"]["headers_missing"] += 1
                severity = SECURITY_HEADERS.get(header_name, {}).get(
                    "severity", "low"
                )
                if severity == "critical":
                    results["summary"]["critical_missing"] += 1
                elif severity == "high":
                    results["summary"]["high_missing"] += 1

    except httpx.ConnectError:
        results["error"] = "Could not connect to the website"
    except httpx.TimeoutException:
        results["error"] = "Connection timed out"
    except Exception as e:
        results["error"] = f"Security scan error: {str(e)}"

    return results


def _check_headers(response: httpx.Response) -> dict:
    """Check presence and values of security headers."""
    header_results = {}

    for header_name, meta in SECURITY_HEADERS.items():
        value = response.headers.get(header_name)
        header_results[header_name] = {
            "present": value is not None,
            "value": value,
            "description": meta["description"],
            "severity": meta["severity"],
            "risk": meta["risk"],
        }

        # Additional analysis for specific headers
        if header_name == "Strict-Transport-Security" and value:
            if "max-age=" in value:
                try:
                    max_age = int(
                        value.split("max-age=")[1].split(";")[0].strip()
                    )
                    header_results[header_name]["max_age_days"] = (
                        max_age // 86400
                    )
                    if max_age < 31536000:  # Less than 1 year
                        header_results[header_name]["warning"] = (
                            f"max-age is {max_age // 86400} days, recommended minimum is 365 days"
                        )
                except (ValueError, IndexError):
                    pass

            header_results[header_name]["includes_subdomains"] = (
                "includeSubDomains" in value
            )
            header_results[header_name]["preload"] = "preload" in value

        elif header_name == "Content-Security-Policy" and value:
            # Check for unsafe directives
            unsafe_flags = []
            if "'unsafe-inline'" in value:
                unsafe_flags.append("unsafe-inline")
            if "'unsafe-eval'" in value:
                unsafe_flags.append("unsafe-eval")
            if unsafe_flags:
                header_results[header_name]["warning"] = (
                    f"Contains unsafe directives: {', '.join(unsafe_flags)}"
                )

    return header_results


def _check_cookies(response: httpx.Response) -> list[dict]:
    """Check cookie security flags."""
    cookies = []
    set_cookie_headers = response.headers.get_list("set-cookie")

    for cookie_str in set_cookie_headers:
        parts = cookie_str.split(";")
        name_value = parts[0].strip()
        name = name_value.split("=")[0].strip() if "=" in name_value else name_value

        flags = cookie_str.lower()
        cookie_info = {
            "name": name,
            "httponly": "httponly" in flags,
            "secure": "secure" in flags,
            "samesite": None,
            "issues": [],
        }

        # Check SameSite
        if "samesite=strict" in flags:
            cookie_info["samesite"] = "Strict"
        elif "samesite=lax" in flags:
            cookie_info["samesite"] = "Lax"
        elif "samesite=none" in flags:
            cookie_info["samesite"] = "None"

        # Flag issues
        if not cookie_info["httponly"]:
            cookie_info["issues"].append(
                "Missing HttpOnly flag — cookie accessible via JavaScript"
            )
        if not cookie_info["secure"]:
            cookie_info["issues"].append(
                "Missing Secure flag — cookie sent over HTTP"
            )
        if cookie_info["samesite"] is None:
            cookie_info["issues"].append(
                "Missing SameSite attribute — vulnerable to CSRF"
            )

        cookies.append(cookie_info)

    return cookies


async def _check_cors(
    client: httpx.AsyncClient, url: str, user_agent: str
) -> dict:
    """Check CORS configuration."""
    cors_result = {
        "allow_origin": None,
        "allow_credentials": False,
        "allow_methods": None,
        "issues": [],
    }

    try:
        # Send preflight-like request with Origin header
        response = await client.options(
            url,
            headers={
                "User-Agent": user_agent,
                "Origin": "https://evil-site.com",
                "Access-Control-Request-Method": "GET",
            },
        )

        acao = response.headers.get("Access-Control-Allow-Origin")
        cors_result["allow_origin"] = acao

        if acao == "*":
            cors_result["issues"].append(
                "Wildcard (*) Access-Control-Allow-Origin — any site can make requests"
            )
        elif acao == "https://evil-site.com":
            cors_result["issues"].append(
                "Origin reflection detected — CORS allows any origin dynamically"
            )

        acac = response.headers.get("Access-Control-Allow-Credentials")
        if acac and acac.lower() == "true":
            cors_result["allow_credentials"] = True
            if acao == "*":
                cors_result["issues"].append(
                    "Wildcard origin with credentials — critical security misconfiguration"
                )

        cors_result["allow_methods"] = response.headers.get(
            "Access-Control-Allow-Methods"
        )

    except Exception:
        cors_result["note"] = "CORS preflight check failed or not applicable"

    return cors_result


def _check_server_exposure(response: httpx.Response) -> dict:
    """Check if server version or technology is exposed."""
    exposure = {
        "server_header": None,
        "x_powered_by": None,
        "x_aspnet_version": None,
        "x_generator": None,
        "issues": [],
    }

    server = response.headers.get("Server")
    if server:
        exposure["server_header"] = server
        # Check if version is included
        import re
        if re.search(r"[\d.]+", server):
            exposure["issues"].append(
                f'Server version exposed: "{server}" — attackers can look up known CVEs'
            )

    x_powered = response.headers.get("X-Powered-By")
    if x_powered:
        exposure["x_powered_by"] = x_powered
        exposure["issues"].append(
            f'X-Powered-By header exposes technology: "{x_powered}"'
        )

    x_aspnet = response.headers.get("X-AspNet-Version")
    if x_aspnet:
        exposure["x_aspnet_version"] = x_aspnet
        exposure["issues"].append(
            f'ASP.NET version exposed: "{x_aspnet}"'
        )

    x_gen = response.headers.get("X-Generator")
    if x_gen:
        exposure["x_generator"] = x_gen
        exposure["issues"].append(
            f'Generator exposed: "{x_gen}"'
        )

    return exposure


def _check_ssl(hostname: str) -> dict:
    """Check SSL/TLS certificate details."""
    ssl_result = {
        "status": "unknown",
        "valid": False,
        "issuer": None,
        "expires_at": None,
        "days_until_expiry": None,
        "protocol": None,
        "issues": [],
    }

    try:
        context = ssl.create_default_context()
        with socket.create_connection(
            (hostname, 443), timeout=10
        ) as sock:
            with context.wrap_socket(
                sock, server_hostname=hostname
            ) as ssock:
                cert = ssock.getpeercert()
                protocol = ssock.version()

                # Parse expiry
                expiry_str = cert.get("notAfter", "")
                if expiry_str:
                    expiry_date = datetime.strptime(
                        expiry_str, "%b %d %H:%M:%S %Y %Z"
                    ).replace(tzinfo=timezone.utc)
                    now = datetime.now(timezone.utc)
                    days_left = (expiry_date - now).days

                    ssl_result["expires_at"] = expiry_date.isoformat()
                    ssl_result["days_until_expiry"] = days_left

                    if days_left < 0:
                        ssl_result["status"] = "expired"
                        ssl_result["issues"].append(
                            f"SSL certificate expired {abs(days_left)} days ago!"
                        )
                    elif days_left < 30:
                        ssl_result["status"] = "expiring_soon"
                        ssl_result["issues"].append(
                            f"SSL certificate expires in {days_left} days"
                        )
                    else:
                        ssl_result["status"] = "valid"
                        ssl_result["valid"] = True

                # Issuer
                issuer_parts = cert.get("issuer", ())
                issuer_dict = {}
                for field in issuer_parts:
                    for key, value in field:
                        issuer_dict[key] = value
                ssl_result["issuer"] = issuer_dict.get(
                    "organizationName", "Unknown"
                )

                # Protocol
                ssl_result["protocol"] = protocol
                if protocol and "TLSv1.0" in protocol:
                    ssl_result["issues"].append(
                        "Using outdated TLS 1.0 — upgrade to TLS 1.2+"
                    )
                elif protocol and "TLSv1.1" in protocol:
                    ssl_result["issues"].append(
                        "Using outdated TLS 1.1 — upgrade to TLS 1.2+"
                    )

    except ssl.SSLCertVerificationError as e:
        ssl_result["status"] = "invalid"
        ssl_result["issues"].append(f"SSL certificate verification failed: {str(e)}")
    except socket.timeout:
        ssl_result["status"] = "timeout"
        ssl_result["issues"].append("SSL connection timed out")
    except Exception as e:
        ssl_result["status"] = "error"
        ssl_result["issues"].append(f"SSL check error: {str(e)}")

    return ssl_result
