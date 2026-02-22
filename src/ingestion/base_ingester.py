"""
Base ingester with retry logic, logging, and raw file persistence.
"""

import json
import logging
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

from config.settings import RAW_DATA_DIR

logger = logging.getLogger(__name__)


class BaseIngester(ABC):
    """Abstract base class for all data ingesters."""

    def __init__(self, source_name: str):
        self.source_name = source_name
        self.raw_dir = RAW_DATA_DIR / source_name
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def extract(self) -> List[Dict]:
        """Extract data from source. Returns list of records."""
        pass

    def save_raw(self, data: Any, filename: str):
        """Save raw data to JSON file."""
        path = self.raw_dir / filename
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)
        logger.info(f"Saved raw data: {path}")

    def load_raw(self, filename: str) -> Any:
        """Load previously saved raw data."""
        path = self.raw_dir / filename
        if not path.exists():
            return None
        with open(path, "r") as f:
            return json.load(f)

    def api_request(self, url: str, params: Dict = None,
                    max_retries: int = 3, backoff: float = 1.0) -> Optional[Dict]:
        """Make an API request with retry logic."""
        for attempt in range(max_retries):
            try:
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(backoff * (2 ** attempt))
                else:
                    logger.error(f"All {max_retries} attempts failed for {url}")
                    return None
