"""Exercise data models."""

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Exercise:
    """Represents an exercise with metadata from Wger API."""
    exercise_id: int
    name: str
    category: str = ""  # e.g. "Chest", "Back", "Legs"
    primary_muscles: str = ""  # comma-separated
    secondary_muscles: str = ""  # comma-separated
    equipment: str = ""  # e.g. "Barbell", "Dumbbell"
    description: str = ""
