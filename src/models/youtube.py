"""YouTube content data models."""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class YouTubeVideo:
    """Represents a YouTube video and its metadata."""
    video_id: str
    title: str
    published_at: str
    description: str = ""
    tags: str = ""  # comma-separated
    duration_seconds: int = 0
    topic: str = ""  # e.g. "workout", "nutrition", "motivation"


@dataclass
class YouTubeDailyMetrics:
    """Daily performance metrics for a YouTube video."""
    video_id: str
    date: str
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0

    @property
    def engagement_rate(self) -> float:
        if self.views == 0:
            return 0.0
        return (self.likes + self.comments + self.shares) / self.views
