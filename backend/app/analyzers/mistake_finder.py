"""
SiteX — Mistake Finder
Matches scan results against mistake rules to generate
actionable findings with evidence and fixes.
"""

from typing import Any
from app.analyzers.mistake_rules import MISTAKE_RULES


def find_mistakes(
    security_data: dict,
    performance_data: dict,
    tech_data: dict,
    dns_data: dict,
    seo_data: dict = None,
) -> list[dict[str, Any]]:
    """
    Match scan data against all mistake rules.
    Returns list of detected mistakes with evidence and fixes.
    """
    mistakes = []

    for rule in MISTAKE_RULES:
        check = rule["check"]
        check_type = check["type"]
        detected = False
        evidence = ""

        # ─── Header missing checks ───
        if check_type == "header_missing":
            header_name = check["header"]
            header_data = security_data.get("headers", {}).get(header_name, {})
            if not header_data.get("present", True):
                detected = True
                evidence = f'Response headers do not contain "{header_name}" — checked all response headers and this critical security header is missing'

        # ─── Header present but bad (info leak) ───
        elif check_type == "header_present_bad":
            header_name = check["header"]
            exposure = security_data.get("server_exposure", {})
            if header_name == "X-Powered-By" and exposure.get("x_powered_by"):
                detected = True
                evidence = f'Found header "X-Powered-By: {exposure["x_powered_by"]}" in response — this exposes your backend technology'

        # ─── SSL status checks ───
        elif check_type == "ssl_status":
            expected_status = check["status"]
            ssl_data = security_data.get("ssl", {})
            if ssl_data.get("status") == expected_status:
                detected = True
                if expected_status == "not_https":
                    evidence = "Site is not using HTTPS — all traffic is unencrypted"
                elif expected_status == "expiring_soon":
                    days = ssl_data.get("days_until_expiry", "?")
                    evidence = f"SSL certificate expires in {days} days"
                elif expected_status == "expired":
                    evidence = "SSL certificate has expired!"

        # ─── Server version exposed ───
        elif check_type == "server_version_exposed":
            exposure = security_data.get("server_exposure", {})
            server_header = exposure.get("server_header", "")
            if exposure.get("issues"):
                detected = True
                evidence = exposure["issues"][0]

        # ─── CORS wildcard ───
        elif check_type == "cors_wildcard":
            cors = security_data.get("cors", {})
            if cors.get("allow_origin") == "*":
                detected = True
                evidence = 'Access-Control-Allow-Origin is set to "*" — any website can make requests to your API'

        # ─── Cookie flag missing ───
        elif check_type == "cookie_missing_flag":
            flag = check["flag"]
            cookies = security_data.get("cookies", [])
            for cookie in cookies:
                if not cookie.get(flag, True):
                    detected = True
                    evidence = f'Cookie "{cookie["name"]}" is missing the {flag} flag'
                    break

        # ─── Performance: No compression ───
        elif check_type == "no_compression":
            compression = performance_data.get("compression", {})
            if not compression.get("enabled", True):
                detected = True
                evidence = "No content-encoding header found in response — response is not compressed"

        # ─── Performance: Slow TTFB ───
        elif check_type == "slow_ttfb":
            ttfb = performance_data.get("ttfb")
            threshold = check["threshold_ms"]
            if ttfb and ttfb > threshold:
                detected = True
                evidence = f"Time to First Byte is {ttfb:.0f}ms — should be under {threshold}ms"

        # ─── Performance: No caching ───
        elif check_type == "no_caching":
            caching = performance_data.get("caching", {})
            cache_control = caching.get("cache_control", "")
            if cache_control in ("Not set", "") and not caching.get("has_etag") and not caching.get("has_last_modified"):
                detected = True
                evidence = "No Cache-Control, ETag, or Last-Modified headers found — browser will re-download resources every visit"

        # ─── Performance: Large page size ───
        elif check_type == "large_page_size":
            page_size = performance_data.get("page_size", 0)
            threshold = check["threshold_bytes"]
            if page_size and page_size > threshold:
                detected = True
                size_str = performance_data.get("page_size_formatted", f"{page_size} bytes")
                evidence = f"Page size is {size_str} — should be under {threshold // 1_000_000}MB"

        # ─── Performance: Not HTTP/2 ───
        elif check_type == "not_http2":
            http_ver = performance_data.get("http_version", "")
            if http_ver and ("1.1" in http_ver or "1.0" in http_ver):
                detected = True
                evidence = f"Site is using {http_ver} — HTTP/2 provides multiplexing for faster loads"

        # ─── Performance: Too many redirects ───
        elif check_type == "too_many_redirects":
            redirects = performance_data.get("redirect_chain", [])
            threshold = check["threshold"]
            if len(redirects) > threshold:
                detected = True
                chain = " → ".join([r["url"] for r in redirects])
                evidence = f"{len(redirects)} redirects detected: {chain}"

        # ─── Performance: No preconnect ───
        elif check_type == "no_preconnect":
            hints = performance_data.get("resource_hints", {})
            if hints.get("preconnect", 0) == 0:
                detected = True
                evidence = "No <link rel=\"preconnect\"> hints found in HTML"

        # ─── DNS: No SPF ───
        elif check_type == "no_spf":
            email_sec = dns_data.get("email_security", {})
            if not email_sec.get("spf"):
                detected = True
                evidence = "No SPF (Sender Policy Framework) TXT record found in DNS"

        # ─── DNS: No DMARC ───
        elif check_type == "no_dmarc":
            email_sec = dns_data.get("email_security", {})
            if not email_sec.get("dmarc"):
                detected = True
                evidence = "No DMARC record found at _dmarc.yourdomain.com"

        # ─── DNS: No IPv6 ───
        elif check_type == "no_ipv6":
            if not dns_data.get("ipv6_supported", True):
                detected = True
                evidence = "No AAAA (IPv6) records found in DNS"

        # ─── Performance: Gzip but not Brotli ───
        elif check_type == "gzip_not_brotli":
            compression = performance_data.get("compression", {})
            if compression.get("gzip") and not compression.get("brotli"):
                detected = True
                evidence = "Site uses gzip compression but not Brotli — Brotli is 15-25% more efficient"

        # ─── SEO: Missing OpenGraph Image ───
        elif check_type == "missing_og_image":
            if seo_data:
                social = seo_data.get("seo", {}).get("social", {})
                if not social.get("og_image") and not social.get("twitter_image"):
                    detected = True
                    evidence = "No OpenGraph (og:image) or Twitter (twitter:image) preview images found in the document head"

        # ─── SEO: Missing Meta Description ───
        elif check_type == "missing_meta_desc":
            if seo_data:
                if not seo_data.get("seo", {}).get("description"):
                    detected = True
                    evidence = "No <meta name=\"description\"> tag found in the document head"

        # ─── A11y: Missing Alt Text ───
        elif check_type == "missing_alt_text":
            if seo_data:
                a11y = seo_data.get("a11y", {})
                if a11y.get("images_missing_alt", 0) > 0:
                    detected = True
                    evidence = f"Found {a11y['images_missing_alt']} image(s) missing an 'alt' attribute (out of {a11y.get('total_images', 0)} total images)"

        # ─── If detected, build the mistake entry ───
        if detected:
            # Determine best fix based on detected tech
            detected_techs = {t["name"] for t in tech_data.get("detected", [])}
            best_fix_key = _pick_best_fix(rule["fixes"], detected_techs)

            mistake = {
                "id": rule["id"],
                "title": rule["title"],
                "category": rule["category"],
                "severity": rule["severity"],
                "prevalence": rule["prevalence"],
                "evidence": evidence,
                "what_it_is": rule.get("what_it_is", "No description provided."),
                "how_it_happens": rule.get("how_it_happens", "No details available."),
                "risk": rule["risk"],
                "fix": rule["fixes"].get(best_fix_key, {}),
                "fix_framework": best_fix_key,
                "all_fixes": rule["fixes"],
                "time_to_fix": rule["time_to_fix"],
            }
            mistakes.append(mistake)

    # Sort by severity: critical > high > medium > low
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    mistakes.sort(key=lambda m: severity_order.get(m["severity"], 4))

    return mistakes


def _pick_best_fix(
    fixes: dict, detected_techs: set[str]
) -> str:
    """Pick the most relevant fix based on detected technologies."""
    # Priority mapping: tech name → fix key
    tech_to_fix = {
        "Next.js": "Next.js",
        "Nuxt.js": "Nuxt.js",
        "React": "Next.js",  # Most React apps use Next.js patterns
        "Nginx": "Nginx",
        "Apache": "Apache",
        "Vercel": "Vercel",
        "Express": "Express",
    }

    for tech, fix_key in tech_to_fix.items():
        if tech in detected_techs and fix_key in fixes:
            return fix_key

    # Fallback: return first available fix
    return next(iter(fixes), "General")
