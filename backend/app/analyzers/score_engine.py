"""
SiteX — Score Engine
Calculates security, performance, and overall scores from scan data.
Assigns letter grades.
"""

from typing import Any


def calculate_scores(
    security_data: dict,
    performance_data: dict,
    mistakes: list[dict],
    seo_data: dict = None,
) -> dict[str, Any]:
    """
    Calculate all scores from scan results and detected mistakes.
    Returns security score, performance score, overall score, and grades.
    """
    security_score = _calc_security_score(security_data, mistakes)
    performance_score = _calc_performance_score(performance_data, mistakes)
    seo_score, a11y_score = _calc_seo_a11y_scores(seo_data, mistakes)

    # Overall: weighted average (40% security, 40% performance, 10% seo, 10% a11y)
    overall_score = int(security_score * 0.4 + performance_score * 0.4 + seo_score * 0.1 + a11y_score * 0.1)

    # Mistake summary counts
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for m in mistakes:
        sev = m.get("severity", "low")
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    return {
        "security": {
            "score": security_score,
            "grade": _score_to_grade(security_score),
        },
        "performance": {
            "score": performance_score,
            "grade": _score_to_grade(performance_score),
        },
        "seo": seo_score,
        "accessibility": a11y_score,
        "overall": {
            "score": overall_score,
            "grade": _score_to_grade(overall_score),
        },
        "mistakes_count": len(mistakes),
        "severity_counts": severity_counts,
    }


def _calc_security_score(
    security_data: dict, mistakes: list[dict]
) -> int:
    """Calculate security score out of 100."""
    score = 100

    # Deduct for missing headers
    summary = security_data.get("summary", {})
    total_headers = summary.get("total_headers_checked", 12)
    missing = summary.get("headers_missing", 0)

    if total_headers > 0:
        header_coverage = (total_headers - missing) / total_headers
        # Headers contribute up to 40 points
        score -= int((1 - header_coverage) * 40)

    # SSL issues: up to 25 points
    ssl = security_data.get("ssl", {})
    ssl_status = ssl.get("status", "unknown")
    if ssl_status == "not_https":
        score -= 25
    elif ssl_status == "expired":
        score -= 25
    elif ssl_status == "expiring_soon":
        score -= 10
    elif ssl_status == "invalid":
        score -= 20
    elif ssl_status == "error":
        score -= 5

    # CORS issues: up to 10 points
    cors = security_data.get("cors", {})
    if cors.get("issues"):
        score -= min(10, len(cors["issues"]) * 5)

    # Cookie issues: up to 10 points
    cookies = security_data.get("cookies", [])
    cookie_issues = sum(len(c.get("issues", [])) for c in cookies)
    score -= min(10, cookie_issues * 3)

    # Server exposure: up to 10 points
    exposure = security_data.get("server_exposure", {})
    if exposure.get("issues"):
        score -= min(10, len(exposure["issues"]) * 5)

    # Additional deductions for security-category mistakes
    sec_mistakes = [m for m in mistakes if m["category"] == "security"]
    for m in sec_mistakes:
        if m["severity"] == "critical":
            score -= 3  # Additional penalty beyond header scoring
        elif m["severity"] == "high":
            score -= 2

    return max(0, min(100, score))


def _calc_performance_score(
    performance_data: dict, mistakes: list[dict]
) -> int:
    """Calculate performance score out of 100."""
    score = 100

    # TTFB: up to 25 points
    ttfb = performance_data.get("ttfb", 0)
    if ttfb:
        if ttfb > 3000:
            score -= 25
        elif ttfb > 1500:
            score -= 20
        elif ttfb > 1000:
            score -= 15
        elif ttfb > 500:
            score -= 8
        elif ttfb > 200:
            score -= 3

    # Compression: up to 20 points
    compression = performance_data.get("compression", {})
    if not compression.get("enabled"):
        score -= 20
    elif compression.get("gzip") and not compression.get("brotli"):
        score -= 5  # Minor deduction for not using brotli

    # Page size: up to 15 points
    page_size = performance_data.get("page_size", 0)
    if page_size:
        if page_size > 5_000_000:
            score -= 15
        elif page_size > 3_000_000:
            score -= 10
        elif page_size > 1_500_000:
            score -= 5

    # HTTP version: up to 10 points
    http_ver = performance_data.get("http_version", "")
    if "1.1" in str(http_ver) or "1.0" in str(http_ver):
        score -= 10

    # Caching: up to 15 points
    caching = performance_data.get("caching", {})
    cache_control = caching.get("cache_control", "Not set")
    if cache_control == "Not set" and not caching.get("has_etag"):
        score -= 15
    elif "no-store" in str(cache_control):
        score -= 5

    # Redirects: up to 10 points
    redirects = performance_data.get("redirect_chain", [])
    if len(redirects) > 3:
        score -= 10
    elif len(redirects) > 2:
        score -= 5

    # Resource hints: up to 5 points
    hints = performance_data.get("resource_hints", {})
    if hints.get("preconnect", 0) == 0 and hints.get("preload", 0) == 0:
        score -= 5

    # If we have PageSpeed data, factor it in
    pagespeed = performance_data.get("pagespeed")
    if pagespeed and pagespeed.get("score"):
        ps_score = pagespeed["score"]
        # Blend: 60% our score, 40% PageSpeed
        score = int(score * 0.6 + ps_score * 0.4)

    return max(0, min(100, score))


def _score_to_grade(score: int) -> str:
    """Convert numeric score to letter grade."""
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"

def _calc_seo_a11y_scores(seo_data: dict, mistakes: list[dict]) -> tuple[int, int]:
    """Calculate SEO and Accessibility scores out of 100."""
    if not seo_data:
        return 100, 100
        
    seo_score = 100
    a11y_score = 100
    
    # Deduct for SEO issues
    seo = seo_data.get("seo", {})
    if not seo.get("title"):
        seo_score -= 30
    if not seo.get("description"):
        seo_score -= 20
    if not seo.get("robots_txt_found"):
        seo_score -= 10
        
    social = seo.get("social", {})
    if not social.get("og_image") and not social.get("twitter_image"):
        seo_score -= 20
        
    # Deduct for A11y issues
    a11y = seo_data.get("a11y", {})
    if not a11y.get("html_lang_present"):
        a11y_score -= 20
        
    missing_alt = a11y.get("images_missing_alt", 0)
    total_images = a11y.get("total_images", 0)
    
    if total_images > 0 and missing_alt > 0:
        penalty = min(50, (missing_alt / total_images) * 100)
        a11y_score -= int(penalty)
        
    return max(0, min(100, seo_score)), max(0, min(100, a11y_score))
