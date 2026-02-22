"""
FitPulse Analytics - Configuration
Central settings for paths, API endpoints, and database location.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project root
PROJECT_ROOT = Path(__file__).parent.parent

# Database
DB_PATH = PROJECT_ROOT / "data" / "fitpulse.duckdb"

# Data directories
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"

# API endpoints
WGER_API_BASE = "https://wger.de/api/v2"
USDA_API_BASE = "https://api.nal.usda.gov/fdc/v1"
YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"

# API keys (optional - seed data works without them)
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
YOUTUBE_CHANNEL_ID = os.getenv("YOUTUBE_CHANNEL_ID", "")
USDA_API_KEY = os.getenv("USDA_API_KEY", "")

# Seed data config
SEED_DAYS = 90
SEED_START_DATE = "2025-11-23"  # 90 days back from ~Feb 2026
