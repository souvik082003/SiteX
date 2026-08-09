"""
SiteX — Performance Scanner
Measures TTFB, page size, compression, HTTP/2, caching, and optionally
uses Google PageSpeed Insights API for Lighthouse data.
"""

import httpx
import time
from typing import Any
from urllib.parse import urlparse

from app.core.config import settings


async def scan_performance(url: str, user_agent: str) -> dict[str, Any]:
    """
    Run performance scan on a URL.
    Returns timing data, size metrics, compression status, and more.
    """
    results = {
        "ttfb": None,
        "total_load_time": None,
        "page_size": None,
        "page_size_formatted": None,
        "compression": {},
        "http_version": None,
        "caching": {},
        "resource_hints": {},
        "redirect_chain": [],
        "pagespeed": None,
        "issues": [],
    }

    try:
        # ─── 1. TTFB and basic timing ───
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=30.0,
            http2=True,
        ) as client:
            start_time = time.monotonic()

            response = await client.get(
                url, headers={"User-Agent": user_agent}
            )

            total_time = time.monotonic() - start_time

            # TTFB approximation (time until first byte)
            results["ttfb"] = round(total_time * 1000, 2)  # ms
            results["total_load_time"] = round(total_time * 1000, 2)

            # Categorize TTFB
            if results["ttfb"] < 200:
                results["ttfb_rating"] = "excellent"
            elif results["ttfb"] < 500:
                results["ttfb_rating"] = "good"
            elif results["ttfb"] < 1000:
                results["ttfb_rating"] = "needs_improvement"
            else:
                results["ttfb_rating"] = "poor"
                results["issues"].append(
                    f"TTFB is {results['ttfb']}ms — should be under 500ms"
                )

            # ─── 2. Page size ───
            content_length = response.headers.get("content-length")
            if content_length:
                size_bytes = int(content_length)
            else:
                size_bytes = len(response.content)

            results["page_size"] = size_bytes
            results["page_size_formatted"] = _format_size(size_bytes)

            if size_bytes > 3_000_000:  # 3MB
                results["issues"].append(
                    f"Page size is {_format_size(size_bytes)} — should be under 3MB for optimal performance"
                )
            elif size_bytes > 1_500_000:  # 1.5MB
                results["issues"].append(
                    f"Page size is {_format_size(size_bytes)} — consider optimizing assets"
                )

            # ─── 3. Compression ───
            content_encoding = response.headers.get("content-encoding", "")
            results["compression"] = {
                "enabled": bool(content_encoding),
                "type": content_encoding if content_encoding else "none",
                "brotli": "br" in content_encoding.lower(),
                "gzip": "gzip" in content_encoding.lower(),
            }

            if not content_encoding:
                results["issues"].append(
                    "No compression detected (no gzip or brotli) — users download up to 70% more data"
                )
            elif "gzip" in content_encoding.lower() and "br" not in content_encoding.lower():
                results["issues"].append(
                    "Using gzip compression — consider upgrading to Brotli for 15-25% better compression"
                )

            # ─── 4. HTTP version ───
            http_version = str(response.http_version)
            results["http_version"] = http_version

            if "1.1" in http_version or "1.0" in http_version:
                results["issues"].append(
                    f"Using {http_version} — HTTP/2 provides multiplexing and header compression for faster loads"
                )

            # ─── 5. Caching headers ───
            cache_control = response.headers.get("cache-control", "")
            etag = response.headers.get("etag")
            last_modified = response.headers.get("last-modified")
            expires = response.headers.get("expires")

            results["caching"] = {
                "cache_control": cache_control or "Not set",
                "has_etag": etag is not None,
                "has_last_modified": last_modified is not None,
                "has_expires": expires is not None,
                "issues": [],
            }

            if not cache_control and not etag and not last_modified:
                results["caching"]["issues"].append(
                    "No caching headers found — static assets should have Cache-Control headers"
                )
                results["issues"].append(
                    "No caching configured — browsers re-download resources on every visit"
                )
            elif "no-store" in cache_control and "no-cache" in cache_control:
                results["caching"]["issues"].append(
                    "Aggressive no-cache policy — may slow repeat visits"
                )

            # ─── 6. Resource hints in HTML ───
            html = response.text
            results["resource_hints"] = {
                "preload": html.count('rel="preload"') + html.count("rel='preload'"),
                "prefetch": html.count('rel="prefetch"') + html.count("rel='prefetch'"),
                "preconnect": html.count('rel="preconnect"') + html.count("rel='preconnect'"),
                "dns_prefetch": html.count('rel="dns-prefetch"') + html.count("rel='dns-prefetch'"),
            }

            if results["resource_hints"]["preconnect"] == 0:
                results["issues"].append(
                    "No preconnect hints found — preconnect to critical third-party domains for faster loads"
                )

            # ─── 7. Redirect chain ───
            results["redirect_chain"] = [
                {
                    "url": str(r.url),
                    "status": r.status_code,
                }
                for r in response.history
            ]

            if len(response.history) > 2:
                results["issues"].append(
                    f"Too many redirects ({len(response.history)}) — each redirect adds latency"
                )

        # ─── 8. PageSpeed Insights (optional) ───
        if settings.PAGESPEED_API_KEY:
            results["pagespeed"] = await _fetch_pagespeed(url)

    except httpx.ConnectError:
        results["error"] = "Could not connect to the website"
    except httpx.TimeoutException:
        results["error"] = "Connection timed out"
    except Exception as e:
        results["error"] = f"Performance scan error: {str(e)}"

    return results


async def _fetch_pagespeed(url: str) -> dict | None:
    """Fetch Google PageSpeed Insights data."""
    try:
        api_url = (
            "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
        )
        params = {
            "url": url,
            "key": settings.PAGESPEED_API_KEY,
            "category": ["PERFORMANCE"],
            "strategy": "MOBILE",
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.get(api_url, params=params)
            data = response.json()

            if "lighthouseResult" not in data:
                return None

            lighthouse = data["lighthouseResult"]
            audits = lighthouse.get("audits", {})

            return {
                "score": int(
                    lighthouse.get("categories", {})
                    .get("performance", {})
                    .get("score", 0) * 100
                ),
                "fcp": audits.get("first-contentful-paint", {}).get(
                    "displayValue", "N/A"
                ),
                "lcp": audits.get("largest-contentful-paint", {}).get(
                    "displayValue", "N/A"
                ),
                "cls": audits.get("cumulative-layout-shift", {}).get(
                    "displayValue", "N/A"
                ),
                "tbt": audits.get("total-blocking-time", {}).get(
                    "displayValue", "N/A"
                ),
                "si": audits.get("speed-index", {}).get(
                    "displayValue", "N/A"
                ),
            }

    except Exception:
        return None


def _format_size(size_bytes: int) -> str:
    """Format bytes into human-readable size."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
