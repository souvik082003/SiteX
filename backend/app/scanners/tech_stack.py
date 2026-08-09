"""
SiteX — Tech Stack Scanner
Detects technologies, frameworks, servers, CDNs, and CMS via HTTP headers,
HTML content analysis, and known signature matching.
"""

import re
import httpx
from bs4 import BeautifulSoup
from typing import Any
from urllib.parse import urlparse


# Technology signatures database
TECH_SIGNATURES = {
    # ─── Frameworks (detected via HTML/JS markers) ───
    "frameworks": [
        {
            "name": "Next.js",
            "category": "Framework",
            "icon": "⚛️",
            "detectors": [
                {"type": "html", "pattern": r"__NEXT_DATA__"},
                {"type": "html", "pattern": r"_next/static"},
                {"type": "html", "pattern": r"__next"},
                {"type": "header", "key": "x-powered-by", "pattern": r"Next\.js"},
            ],
        },
        {
            "name": "Nuxt.js",
            "category": "Framework",
            "icon": "💚",
            "detectors": [
                {"type": "html", "pattern": r"__NUXT__"},
                {"type": "html", "pattern": r"_nuxt/"},
                {"type": "header", "key": "x-powered-by", "pattern": r"Nuxt"},
            ],
        },
        {
            "name": "React",
            "category": "Framework",
            "icon": "⚛️",
            "detectors": [
                {"type": "html", "pattern": r'data-reactroot'},
                {"type": "html", "pattern": r'react\.production\.min\.js'},
                {"type": "html", "pattern": r'react-dom'},
                {"type": "html", "pattern": r"__REACT_DEVTOOLS"},
            ],
        },
        {
            "name": "Vue.js",
            "category": "Framework",
            "icon": "💚",
            "detectors": [
                {"type": "html", "pattern": r'v-cloak'},
                {"type": "html", "pattern": r"vue\.runtime"},
                {"type": "html", "pattern": r'data-v-[a-f0-9]'},
                {"type": "html", "pattern": r'id="app"'},
            ],
        },
        {
            "name": "Angular",
            "category": "Framework",
            "icon": "🅰️",
            "detectors": [
                {"type": "html", "pattern": r"ng-version"},
                {"type": "html", "pattern": r"ng-app"},
                {"type": "html", "pattern": r'angular\.min\.js'},
            ],
        },
        {
            "name": "Svelte",
            "category": "Framework",
            "icon": "🔥",
            "detectors": [
                {"type": "html", "pattern": r"svelte-[a-z0-9]"},
                {"type": "html", "pattern": r"__svelte"},
            ],
        },
        {
            "name": "Gatsby",
            "category": "Framework",
            "icon": "💜",
            "detectors": [
                {"type": "html", "pattern": r"___gatsby"},
                {"type": "html", "pattern": r"gatsby-"},
                {"type": "header", "key": "x-powered-by", "pattern": r"Gatsby"},
            ],
        },
        {
            "name": "Remix",
            "category": "Framework",
            "icon": "💿",
            "detectors": [
                {"type": "html", "pattern": r"__remix"},
                {"type": "html", "pattern": r"remix-run"},
            ],
        },
        {
            "name": "Astro",
            "category": "Framework",
            "icon": "🚀",
            "detectors": [
                {"type": "html", "pattern": r"astro-[a-z]"},
                {"type": "meta", "name": "generator", "pattern": r"Astro"},
            ],
        },
    ],
    # ─── CSS Frameworks ───
    "css_frameworks": [
        {
            "name": "Tailwind CSS",
            "category": "CSS Framework",
            "icon": "🎨",
            "detectors": [
                {"type": "html", "pattern": r'class="[^"]*(?:flex|grid|p-\d|m-\d|text-(?:sm|lg|xl)|bg-|rounded|shadow)[^"]*"'},
            ],
        },
        {
            "name": "Bootstrap",
            "category": "CSS Framework",
            "icon": "🅱️",
            "detectors": [
                {"type": "html", "pattern": r"bootstrap\.min\.(css|js)"},
                {"type": "html", "pattern": r'class="[^"]*(?:container|row|col-(?:sm|md|lg|xl))[^"]*"'},
            ],
        },
        {
            "name": "Material UI",
            "category": "CSS Framework",
            "icon": "🎨",
            "detectors": [
                {"type": "html", "pattern": r"MuiBox|Mui[A-Z]"},
                {"type": "html", "pattern": r"@mui/material"},
            ],
        },
    ],
    # ─── CMS ───
    "cms": [
        {
            "name": "WordPress",
            "category": "CMS",
            "icon": "📝",
            "detectors": [
                {"type": "html", "pattern": r"wp-content"},
                {"type": "html", "pattern": r"wp-includes"},
                {"type": "meta", "name": "generator", "pattern": r"WordPress"},
                {"type": "header", "key": "x-powered-by", "pattern": r"WordPress"},
            ],
        },
        {
            "name": "Ghost",
            "category": "CMS",
            "icon": "👻",
            "detectors": [
                {"type": "html", "pattern": r"ghost-url"},
                {"type": "meta", "name": "generator", "pattern": r"Ghost"},
                {"type": "header", "key": "x-powered-by", "pattern": r"Ghost"},
            ],
        },
        {
            "name": "Shopify",
            "category": "CMS",
            "icon": "🛒",
            "detectors": [
                {"type": "html", "pattern": r"cdn\.shopify\.com"},
                {"type": "html", "pattern": r"Shopify\.theme"},
                {"type": "header", "key": "x-shopify-stage", "pattern": r".+"},
            ],
        },
        {
            "name": "Webflow",
            "category": "CMS",
            "icon": "🌐",
            "detectors": [
                {"type": "html", "pattern": r"webflow"},
                {"type": "meta", "name": "generator", "pattern": r"Webflow"},
            ],
        },
        {
            "name": "Wix",
            "category": "CMS",
            "icon": "✨",
            "detectors": [
                {"type": "html", "pattern": r"wix\.com"},
                {"type": "html", "pattern": r"X-Wix"},
            ],
        },
    ],
    # ─── Servers ───
    "servers": [
        {"name": "Nginx", "category": "Server", "icon": "🟢",
         "detectors": [{"type": "header", "key": "server", "pattern": r"nginx"}]},
        {"name": "Apache", "category": "Server", "icon": "🪶",
         "detectors": [{"type": "header", "key": "server", "pattern": r"Apache"}]},
        {"name": "Cloudflare", "category": "Server/CDN", "icon": "☁️",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"cloudflare"},
            {"type": "header", "key": "cf-ray", "pattern": r".+"},
         ]},
        {"name": "Vercel", "category": "Hosting", "icon": "▲",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"Vercel"},
            {"type": "header", "key": "x-vercel-id", "pattern": r".+"},
         ]},
        {"name": "Netlify", "category": "Hosting", "icon": "🌐",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"Netlify"},
            {"type": "header", "key": "x-nf-request-id", "pattern": r".+"},
         ]},
        {"name": "AWS", "category": "Cloud", "icon": "☁️",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"AmazonS3|CloudFront"},
            {"type": "header", "key": "x-amz-request-id", "pattern": r".+"},
         ]},
        {"name": "Google Cloud", "category": "Cloud", "icon": "☁️",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"Google Frontend|gws"},
            {"type": "header", "key": "x-goog-", "pattern": r".+"},
         ]},
        {"name": "IIS", "category": "Server", "icon": "🪟",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"Microsoft-IIS"},
         ]},
        {"name": "LiteSpeed", "category": "Server", "icon": "⚡",
         "detectors": [
            {"type": "header", "key": "server", "pattern": r"LiteSpeed"},
         ]},
    ],
    # ─── Analytics / Tracking ───
    "analytics": [
        {
            "name": "Google Analytics",
            "category": "Analytics",
            "icon": "📊",
            "detectors": [
                {"type": "html", "pattern": r"google-analytics\.com|gtag|googletagmanager\.com|GA_TRACKING_ID|ga\.js|analytics\.js"},
            ],
        },
        {
            "name": "Google Tag Manager",
            "category": "Analytics",
            "icon": "🏷️",
            "detectors": [
                {"type": "html", "pattern": r"googletagmanager\.com/gtm"},
            ],
        },
        {
            "name": "Hotjar",
            "category": "Analytics",
            "icon": "🔥",
            "detectors": [
                {"type": "html", "pattern": r"hotjar\.com|hj\.js"},
            ],
        },
        {
            "name": "Plausible",
            "category": "Analytics",
            "icon": "📈",
            "detectors": [
                {"type": "html", "pattern": r"plausible\.io"},
            ],
        },
        {
            "name": "Vercel Analytics",
            "category": "Analytics",
            "icon": "▲",
            "detectors": [
                {"type": "html", "pattern": r"vitals\.vercel-insights|va\.vercel-scripts"},
            ],
        },
    ],
}


async def scan_tech_stack(url: str, user_agent: str, html: str = None) -> dict[str, Any]:
    """
    Scan a URL for technology stack detection.
    Returns detected technologies grouped by category.
    """
    results = {
        "detected": [],
        "categories": {},
        "raw_headers": {},
        "meta_generator": None,
        "language": None,
    }

    try:
        async with httpx.AsyncClient(
            follow_redirects=True, timeout=20.0, http2=True
        ) as client:
            response = await client.get(
                url, headers={"User-Agent": user_agent}
            )

            html_content = html or response.text
            headers = dict(response.headers)
            results["raw_headers"] = {
                k: v for k, v in headers.items()
                if k.lower() in (
                    "server", "x-powered-by", "x-generator",
                    "x-vercel-id", "x-nf-request-id", "cf-ray",
                    "x-shopify-stage", "x-amz-request-id",
                )
            }

            # Parse HTML for meta tags and content analysis
            soup = BeautifulSoup(html_content, "html.parser")

            # Extract meta generator
            gen_meta = soup.find("meta", attrs={"name": "generator"})
            if gen_meta and gen_meta.get("content"):
                results["meta_generator"] = gen_meta["content"]

            # Detect language from html tag
            html_tag = soup.find("html")
            if html_tag and html_tag.get("lang"):
                results["language"] = html_tag["lang"]

            # Run all technology detectors
            for category_key, tech_list in TECH_SIGNATURES.items():
                for tech in tech_list:
                    detected = False
                    evidence = []

                    for detector in tech["detectors"]:
                        match = _run_detector(
                            detector, html_content, headers, soup
                        )
                        if match:
                            detected = True
                            evidence.append(match)

                    if detected:
                        tech_entry = {
                            "name": tech["name"],
                            "category": tech["category"],
                            "icon": tech["icon"],
                            "evidence": evidence,
                            "confidence": _calc_confidence(evidence),
                        }
                        results["detected"].append(tech_entry)

                        # Group by category
                        cat = tech["category"]
                        if cat not in results["categories"]:
                            results["categories"][cat] = []
                        results["categories"][cat].append(tech["name"])

            # Detect programming language from detected techs
            results["language_stack"] = _detect_language(results["detected"])

    except httpx.ConnectError:
        results["error"] = "Could not connect to the website"
    except httpx.TimeoutException:
        results["error"] = "Connection timed out"
    except Exception as e:
        results["error"] = f"Tech stack scan error: {str(e)}"

    return results


def _run_detector(
    detector: dict, html: str, headers: dict, soup: BeautifulSoup
) -> str | None:
    """Run a single detector and return evidence string if matched."""
    dtype = detector["type"]

    if dtype == "html":
        pattern = detector["pattern"]
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            # Get some context around the match
            start = max(0, match.start() - 20)
            end = min(len(html), match.end() + 20)
            snippet = html[start:end].strip()
            return f"Found in HTML: ...{snippet}..."

    elif dtype == "header":
        key = detector["key"].lower()
        pattern = detector["pattern"]
        for h_key, h_value in headers.items():
            if h_key.lower() == key:
                if re.search(pattern, h_value, re.IGNORECASE):
                    return f'Header "{h_key}: {h_value}"'

    elif dtype == "meta":
        meta_name = detector.get("name", "")
        pattern = detector["pattern"]
        meta_tag = soup.find(
            "meta", attrs={"name": re.compile(meta_name, re.IGNORECASE)}
        )
        if meta_tag:
            content = meta_tag.get("content", "")
            if re.search(pattern, content, re.IGNORECASE):
                return f'Meta tag: <meta name="{meta_name}" content="{content}">'

    return None


def _calc_confidence(evidence: list[str]) -> str:
    """Calculate detection confidence based on evidence count."""
    if len(evidence) >= 3:
        return "high"
    elif len(evidence) == 2:
        return "medium"
    return "low"


def _detect_language(detected_techs: list[dict]) -> dict:
    """Infer programming language from detected technologies."""
    lang_map = {
        "JavaScript": [
            "Next.js", "Nuxt.js", "React", "Vue.js", "Angular",
            "Svelte", "Gatsby", "Remix", "Astro",
        ],
        "TypeScript": ["Next.js", "Angular"],  # Lower priority
        "PHP": ["WordPress"],
        "Ruby": [],
        "Python": [],
    }

    detected_names = {t["name"] for t in detected_techs}
    languages = []

    for lang, tech_names in lang_map.items():
        for tn in tech_names:
            if tn in detected_names:
                if lang not in languages:
                    languages.append(lang)

    return {
        "primary": languages[0] if languages else "Unknown",
        "all": languages if languages else ["Unknown"],
    }
