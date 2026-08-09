"""
SiteX — Database Module
Async SQLite database setup and operations.
"""

import aiosqlite
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.core.config import settings


# Ensure data directory exists
Path(settings.DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)


async def get_db() -> aiosqlite.Connection:
    """Get a database connection."""
    db = await aiosqlite.connect(settings.DATABASE_PATH)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    """Initialize database tables."""
    db = await get_db()
    try:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id TEXT PRIMARY KEY,
                url TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                progress INTEGER NOT NULL DEFAULT 0,
                progress_message TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                completed_at TEXT,
                results_json TEXT,
                error TEXT
            )
        """)
        await db.commit()
    finally:
        await db.close()


async def create_scan(url: str) -> str:
    """Create a new scan record. Returns scan ID."""
    scan_id = str(uuid.uuid4())[:8]
    now = datetime.now(timezone.utc).isoformat()

    db = await get_db()
    try:
        await db.execute(
            """
            INSERT INTO scans (id, url, status, progress, progress_message, created_at)
            VALUES (?, ?, 'pending', 0, 'Initializing scan...', ?)
            """,
            (scan_id, url, now),
        )
        await db.commit()
    finally:
        await db.close()

    return scan_id


async def update_scan_progress(
    scan_id: str, progress: int, message: str
):
    """Update scan progress."""
    db = await get_db()
    try:
        await db.execute(
            """
            UPDATE scans SET progress = ?, progress_message = ?, status = 'scanning'
            WHERE id = ?
            """,
            (progress, message, scan_id),
        )
        await db.commit()
    finally:
        await db.close()


async def complete_scan(scan_id: str, results: dict):
    """Mark scan as complete with results."""
    now = datetime.now(timezone.utc).isoformat()
    db = await get_db()
    try:
        await db.execute(
            """
            UPDATE scans
            SET status = 'completed', progress = 100,
                progress_message = 'Scan complete!',
                completed_at = ?, results_json = ?
            WHERE id = ?
            """,
            (now, json.dumps(results), scan_id),
        )
        await db.commit()
    finally:
        await db.close()


async def fail_scan(scan_id: str, error: str):
    """Mark scan as failed."""
    now = datetime.now(timezone.utc).isoformat()
    db = await get_db()
    try:
        await db.execute(
            """
            UPDATE scans
            SET status = 'failed', completed_at = ?, error = ?
            WHERE id = ?
            """,
            (now, error, scan_id),
        )
        await db.commit()
    finally:
        await db.close()


async def get_scan(scan_id: str) -> Optional[dict]:
    """Get scan by ID."""
    db = await get_db()
    try:
        cursor = await db.execute(
            "SELECT * FROM scans WHERE id = ?", (scan_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None

        result = dict(row)
        if result.get("results_json"):
            result["results"] = json.loads(result["results_json"])
            del result["results_json"]
        else:
            result["results"] = None

        return result
    finally:
        await db.close()

async def get_recent_scan_for_url(url: str, hours: int = 24) -> Optional[dict]:
    """Get the most recent completed scan for a URL if it happened within X hours."""
    from datetime import timedelta
    
    cutoff_time = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
    db = await get_db()
    try:
        # Order by completed_at descending to get the newest one
        cursor = await db.execute(
            """
            SELECT * FROM scans 
            WHERE url = ? AND status = 'completed' AND completed_at > ?
            ORDER BY completed_at DESC LIMIT 1
            """, 
            (url, cutoff_time)
        )
        row = await cursor.fetchone()
        if row is None:
            return None

        result = dict(row)
        if result.get("results_json"):
            result["results"] = json.loads(result["results_json"])
            del result["results_json"]
        else:
            result["results"] = None

        return result
    finally:
        await db.close()
