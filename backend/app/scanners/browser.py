"""
SiteX — Browser Scanner
Uses Playwright to render Single Page Applications (SPAs) and capture the final DOM.
"""

import asyncio
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError

async def get_rendered_html(url: str, user_agent: str, timeout_ms: int = 15000) -> str:
    """
    Launch a headless browser, navigate to the URL, wait for network idle,
    and return the fully rendered HTML string.
    """
    try:
        async with async_playwright() as p:
            # Launch chromium in headless mode
            browser = await p.chromium.launch(headless=True)
            
            # Create a context with our custom user agent
            context = await browser.new_context(user_agent=user_agent)
            
            # Create a new page
            page = await context.new_page()
            
            # Navigate and wait for the network to be idle (meaning JS has finished loading)
            try:
                await page.goto(url, wait_until="networkidle", timeout=timeout_ms)
            except PlaywrightTimeoutError:
                # If networkidle times out, fallback to domcontentloaded
                print(f"[Browser] networkidle timed out for {url}, falling back to domcontentloaded")
                # We still capture whatever HTML is currently there
                
            # Get the final HTML
            html = await page.content()
            
            await browser.close()
            return html
            
    except Exception as e:
        print(f"[Browser] Failed to render HTML for {url}: {e}")
        return ""
