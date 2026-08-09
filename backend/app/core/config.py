"""
SiteX — Core Configuration
Environment variables and application settings.
"""

from pydantic_settings import BaseSettings
from pathlib import Path
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "SiteX"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_PATH: str = str(
        Path(__file__).parent.parent.parent / "data" / "sitex.db"
    )

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
    ]

    # Scanner settings
    SCAN_TIMEOUT: int = 30  # seconds per scanner
    MAX_CONCURRENT_SCANS: int = 5
    USER_AGENT: str = (
        "Mozilla/5.0 (compatible; SiteX/1.0; +https://sitex.dev)"
    )

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 10

    # External APIs
    PAGESPEED_API_KEY: str = ""  # Google PageSpeed Insights
    CLAUDE_API_KEY: str = ""  # Claude AI Explainer

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
