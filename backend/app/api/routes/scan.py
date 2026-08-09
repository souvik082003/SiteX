"""
SiteX — Scan API Routes
POST /api/scan     → Start a new scan
GET  /api/scan/{id} → Get scan status/results
GET  /api/health   → Health check
"""

import asyncio
import re
from urllib.parse import urlparse

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, field_validator

from app.core.config import settings
from app.core.database import (
    create_scan,
    get_scan,
    update_scan_progress,
    complete_scan,
    fail_scan,
    get_recent_scan_for_url,
)
from app.scanners.security import scan_security
from app.scanners.tech_stack import scan_tech_stack
from app.scanners.performance import scan_performance
from app.scanners.dns_scanner import scan_dns
from app.scanners.seo_a11y import scan_seo_a11y
from app.scanners.browser import get_rendered_html
from app.analyzers.mistake_finder import find_mistakes
from app.analyzers.score_engine import calculate_scores
from app.ai.explainer import generate_explanations

router = APIRouter()


# ─── Request/Response Models ───


class ScanRequest(BaseModel):
    url: str

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        v = v.strip()

        # Add scheme if missing
        if not v.startswith(("http://", "https://")):
            v = "https://" + v

        # Basic URL validation
        parsed = urlparse(v)
        if not parsed.hostname:
            raise ValueError("Invalid URL — could not parse hostname")

        # Block internal/private IPs (SSRF protection)
        hostname = parsed.hostname.lower()
        blocked = [
            "localhost", "127.0.0.1", "0.0.0.0",
            "169.254.", "10.", "172.16.", "172.17.",
            "172.18.", "172.19.", "172.20.", "172.21.",
            "172.22.", "172.23.", "172.24.", "172.25.",
            "172.26.", "172.27.", "172.28.", "172.29.",
            "172.30.", "172.31.", "192.168.",
        ]
        for b in blocked:
            if hostname.startswith(b) or hostname == b.rstrip("."):
                raise ValueError(
                    "Cannot scan internal/private IP addresses"
                )

        # Must have a valid-looking domain
        if "." not in hostname and hostname != "localhost":
            raise ValueError("Invalid domain — must contain a dot (e.g., example.com)")

        return v


class ScanResponse(BaseModel):
    scan_id: str
    status: str
    message: str


# ─── Routes ───


@router.get("/health")
async def health_check():
    """Server health check."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@router.post("/scan", response_model=ScanResponse)
async def start_scan(
    request: ScanRequest,
    background_tasks: BackgroundTasks,
):
    """Start a new website scan."""
    # Phase 1 Scalability: Check cache for recent scan (24 hours)
    recent_scan = await get_recent_scan_for_url(request.url, hours=24)
    if recent_scan:
        return ScanResponse(
            scan_id=recent_scan["id"],
            status="completed",
            message=f"Returned cached results from {recent_scan['completed_at']}",
        )

    # Create new scan record
    scan_id = await create_scan(request.url)

    # Run scan in background
    background_tasks.add_task(run_full_scan, scan_id, request.url)

    return ScanResponse(
        scan_id=scan_id,
        status="scanning",
        message=f"Scan started for {request.url}",
    )


@router.get("/scan/{scan_id}")
async def get_scan_status(scan_id: str):
    """Get scan status and results."""
    scan = await get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scan


# ─── Background Scan Task ───


async def run_full_scan(scan_id: str, url: str):
    """
    Run the complete scan pipeline in the background.
    Executes all 4 scanners in parallel, then analyzes mistakes and scores.
    """
    try:
        user_agent = settings.USER_AGENT

        # ─── Step 1: Render DOM with Playwright ───
        await update_scan_progress(scan_id, 10, "Rendering SPA with headless browser...")
        html = await get_rendered_html(url, user_agent)
        
        # ─── Step 2: Run all scanners in parallel ───
        await update_scan_progress(scan_id, 20, "Starting parallel scanners...")

        # Run all 5 scanners concurrently
        security_task = asyncio.create_task(scan_security(url, user_agent))
        tech_task = asyncio.create_task(scan_tech_stack(url, user_agent, html=html))
        performance_task = asyncio.create_task(scan_performance(url, user_agent))
        dns_task = asyncio.create_task(scan_dns(url))
        seo_task = asyncio.create_task(scan_seo_a11y(url, user_agent, html=html))

        await update_scan_progress(scan_id, 20, "Checking security headers & SSL...")
        security_data = await security_task
        
        await update_scan_progress(scan_id, 35, "Analyzing tech stack...")
        tech_data = await tech_task
        
        await update_scan_progress(scan_id, 50, "Measuring performance...")
        performance_data = await performance_task
        
        await update_scan_progress(scan_id, 60, "Scanning DNS records...")
        dns_data = await dns_task

        await update_scan_progress(scan_id, 70, "Checking SEO & Accessibility...")
        seo_data = await seo_task

        await update_scan_progress(scan_id, 80, "Finding mistakes...")
        # ─── Step 2: Find mistakes ───
        mistakes = find_mistakes(
            security_data, performance_data, tech_data, dns_data, seo_data
        )
        await update_scan_progress(scan_id, 85, "Calculating scores...")

        # ─── Step 3: Calculate scores ───
        scores = calculate_scores(
            security_data, performance_data, mistakes
        )
        await update_scan_progress(scan_id, 90, "Generating explanations...")

        # ─── Step 4: Generate AI explanations ───
        explanations = await generate_explanations(
            mistakes, tech_data, scores
        )
        await update_scan_progress(scan_id, 95, "Finalizing report...")

        # ─── Step 5: Compile final results ───
        results = {
            "url": url,
            "scores": scores,
            "security": security_data,
            "tech_stack": tech_data,
            "performance": performance_data,
            "dns": dns_data,
            "seo_a11y": seo_data,
            "mistakes": mistakes,
            "explanations": explanations,
        }

        await complete_scan(scan_id, results)

    except Exception as e:
        await fail_scan(scan_id, str(e))
