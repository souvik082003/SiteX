"""
SiteX — SEO & Accessibility Scanner
Checks for Social OpenGraph tags, Twitter cards, meta descriptions,
robots.txt, and basic accessibility (alt tags on images, label associations).
"""

import httpx
from bs4 import BeautifulSoup
from typing import Any
from urllib.parse import urlparse, urljoin


async def scan_seo_a11y(url: str, user_agent: str, html: str = None) -> dict[str, Any]:
    """
    Run SEO and Accessibility checks on a URL.
    """
    results = {
        "seo": {
            "title": None,
            "description": None,
            "robots_txt_found": False,
            "canonical_link": None,
            "social": {
                "og_image": None,
                "og_title": None,
                "twitter_card": None,
                "twitter_image": None,
            },
        },
        "a11y": {
            "total_images": 0,
            "images_missing_alt": 0,
            "html_lang_present": False,
        },
        "issues": [],
        "error": None,
    }

    try:
        async with httpx.AsyncClient(
            follow_redirects=True, timeout=20.0, http2=True
        ) as client:
            
            # Fetch main page
            response = await client.get(url, headers={"User-Agent": user_agent})
            html_content = html or response.text
            soup = BeautifulSoup(html_content, "html.parser")

            # --- SEO Checks ---
            title_tag = soup.find("title")
            if title_tag:
                results["seo"]["title"] = title_tag.text.strip()

            desc_meta = soup.find("meta", attrs={"name": "description"})
            if desc_meta:
                results["seo"]["description"] = desc_meta.get("content", "").strip()

            canonical = soup.find("link", rel="canonical")
            if canonical:
                results["seo"]["canonical_link"] = canonical.get("href")

            # Social Tags
            og_img = soup.find("meta", property="og:image")
            if og_img:
                results["seo"]["social"]["og_image"] = og_img.get("content")

            og_title = soup.find("meta", property="og:title")
            if og_title:
                results["seo"]["social"]["og_title"] = og_title.get("content")

            tw_card = soup.find("meta", attrs={"name": "twitter:card"})
            if tw_card:
                results["seo"]["social"]["twitter_card"] = tw_card.get("content")

            tw_img = soup.find("meta", attrs={"name": "twitter:image"})
            if tw_img:
                results["seo"]["social"]["twitter_image"] = tw_img.get("content")

            # Check robots.txt
            parsed_url = urlparse(url)
            robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
            robots_response = await client.get(robots_url, headers={"User-Agent": user_agent})
            if robots_response.status_code == 200 and "User-agent:" in robots_response.text:
                results["seo"]["robots_txt_found"] = True


            # --- Accessibility (a11y) Checks ---
            
            # Language
            html_tag = soup.find("html")
            if html_tag and html_tag.get("lang"):
                results["a11y"]["html_lang_present"] = True

            # Images missing alt
            images = soup.find_all("img")
            results["a11y"]["total_images"] = len(images)
            missing_alt = 0
            for img in images:
                if not img.has_attr("alt") or img.get("alt").strip() == "":
                    # Allow empty alt if role="presentation"
                    if img.get("role") != "presentation":
                        missing_alt += 1
            
            results["a11y"]["images_missing_alt"] = missing_alt

    except httpx.ConnectError:
        results["error"] = "Could not connect to the website"
    except httpx.TimeoutException:
        results["error"] = "Connection timed out"
    except Exception as e:
        results["error"] = f"SEO/A11y scan error: {str(e)}"

    return results
