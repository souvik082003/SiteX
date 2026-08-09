"""
SiteX — DNS Scanner
Discovers DNS records, nameservers, CDN providers, hosting info, and
email security records (SPF, DKIM, DMARC).
"""

import dns.resolver
import socket
from typing import Any
from urllib.parse import urlparse


# Known CDN/hosting provider CNAME patterns
CDN_PATTERNS = {
    "cloudflare": "Cloudflare",
    "cloudfront": "Amazon CloudFront",
    "akamai": "Akamai",
    "fastly": "Fastly",
    "edgecast": "Edgecast (Edgio)",
    "azureedge": "Azure CDN",
    "googleusercontent": "Google Cloud",
    "netlify": "Netlify",
    "vercel": "Vercel",
    "herokuapp": "Heroku",
    "pantheon": "Pantheon",
    "wpengine": "WP Engine",
    "squarespace": "Squarespace",
    "shopify": "Shopify",
    "ghost.io": "Ghost",
    "github.io": "GitHub Pages",
    "gitlab.io": "GitLab Pages",
    "firebase": "Firebase",
    "surge.sh": "Surge",
    "render.com": "Render",
    "fly.dev": "Fly.io",
    "railway.app": "Railway",
    "digitalocean": "DigitalOcean",
    "linode": "Linode (Akamai)",
    "vultr": "Vultr",
    "bunnycdn": "BunnyCDN",
    "stackpath": "StackPath",
    "sucuri": "Sucuri",
    "incapsula": "Imperva (Incapsula)",
    "keycdn": "KeyCDN",
}

# Known nameserver patterns for hosting providers
NS_PATTERNS = {
    "cloudflare": "Cloudflare",
    "domaincontrol": "GoDaddy",
    "awsdns": "AWS Route 53",
    "googledomains": "Google Domains",
    "registrar-servers": "Namecheap",
    "ns.digitalocean": "DigitalOcean",
    "linode": "Linode",
    "vultr": "Vultr",
    "hetzner": "Hetzner",
    "hostinger": "Hostinger",
    "bluehost": "Bluehost",
    "siteground": "SiteGround",
    "name-services": "Network Solutions",
    "dns.he.net": "Hurricane Electric",
}


async def scan_dns(url: str) -> dict[str, Any]:
    """
    Run DNS scan on a URL.
    Returns DNS records, CDN detection, hosting info.
    """
    parsed = urlparse(url)
    hostname = parsed.hostname or ""

    results = {
        "hostname": hostname,
        "a_records": [],
        "aaaa_records": [],
        "cname_chain": [],
        "nameservers": [],
        "mx_records": [],
        "txt_records": [],
        "cdn_detected": None,
        "hosting_provider": None,
        "dns_provider": None,
        "email_security": {
            "spf": None,
            "dmarc": None,
            "dkim_likely": False,
        },
        "ipv6_supported": False,
        "issues": [],
    }

    if not hostname:
        results["error"] = "Could not parse hostname from URL"
        return results

    # Get base domain for NS/MX/TXT lookups
    domain_parts = hostname.split(".")
    if len(domain_parts) > 2:
        base_domain = ".".join(domain_parts[-2:])
    else:
        base_domain = hostname

    resolver = dns.resolver.Resolver()
    resolver.timeout = 10
    resolver.lifetime = 10

    # ─── 1. A Records ───
    try:
        answers = resolver.resolve(hostname, "A")
        results["a_records"] = [str(r) for r in answers]
    except Exception:
        results["issues"].append("No A records found")

    # ─── 2. AAAA Records (IPv6) ───
    try:
        answers = resolver.resolve(hostname, "AAAA")
        results["aaaa_records"] = [str(r) for r in answers]
        results["ipv6_supported"] = True
    except Exception:
        results["ipv6_supported"] = False

    # ─── 3. CNAME Chain ───
    try:
        answers = resolver.resolve(hostname, "CNAME")
        for r in answers:
            cname = str(r.target).rstrip(".")
            results["cname_chain"].append(cname)

            # Detect CDN from CNAME
            for pattern, cdn_name in CDN_PATTERNS.items():
                if pattern in cname.lower():
                    results["cdn_detected"] = cdn_name
                    break
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
        pass
    except Exception:
        pass

    # If no CDN from CNAME, check A record IPs against known ranges
    if not results["cdn_detected"] and results["a_records"]:
        try:
            # Reverse DNS lookup on first IP
            ip = results["a_records"][0]
            try:
                reverse_name = socket.gethostbyaddr(ip)
                reverse_hostname = reverse_name[0].lower()
                for pattern, cdn_name in CDN_PATTERNS.items():
                    if pattern in reverse_hostname:
                        results["cdn_detected"] = cdn_name
                        break
                if not results["cdn_detected"]:
                    results["hosting_provider"] = reverse_name[0]
            except socket.herror:
                pass
        except Exception:
            pass

    # ─── 4. Nameservers ───
    try:
        answers = resolver.resolve(base_domain, "NS")
        for r in answers:
            ns = str(r.target).rstrip(".")
            results["nameservers"].append(ns)

            # Detect DNS provider
            for pattern, provider in NS_PATTERNS.items():
                if pattern in ns.lower():
                    results["dns_provider"] = provider
                    break
    except Exception:
        results["issues"].append("Could not resolve nameservers")

    # ─── 5. MX Records ───
    try:
        answers = resolver.resolve(base_domain, "MX")
        for r in answers:
            mx = {
                "priority": r.preference,
                "host": str(r.exchange).rstrip("."),
            }
            results["mx_records"].append(mx)
    except Exception:
        pass

    # ─── 6. TXT Records (SPF, DMARC) ───
    try:
        answers = resolver.resolve(base_domain, "TXT")
        for r in answers:
            txt = str(r).strip('"')
            results["txt_records"].append(txt)

            if txt.startswith("v=spf1"):
                results["email_security"]["spf"] = txt
    except Exception:
        pass

    # Check DMARC
    try:
        dmarc_domain = f"_dmarc.{base_domain}"
        answers = resolver.resolve(dmarc_domain, "TXT")
        for r in answers:
            txt = str(r).strip('"')
            if "v=DMARC1" in txt:
                results["email_security"]["dmarc"] = txt
    except Exception:
        pass

    # ─── Issues summary ───
    if not results["ipv6_supported"]:
        results["issues"].append(
            "No IPv6 support — consider adding AAAA records for modern connectivity"
        )

    if not results["email_security"]["spf"]:
        results["issues"].append(
            "No SPF record found — domain vulnerable to email spoofing"
        )

    if not results["email_security"]["dmarc"]:
        results["issues"].append(
            "No DMARC record found — email authentication policy missing"
        )

    return results
