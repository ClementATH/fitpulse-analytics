"""
Workout data models - ported from fitness-data-engineering-bootcamp.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class WorkoutSet:
    """Represents a single set in a workout."""
    exercise: str
    reps: int
    weight: float
    rpe: float  # Rate of Perceived Exertion (1-10)
    date: str
    set_number: int = 0
    notes: str = ""

    @property
    def volume(self) -> float:
        return self.reps * self.weight

    @property
    def estimated_1rm(self) -> float:
        """Epley formula for estimated 1RM."""
        if self.reps == 1:
            return self.weight
        return self.weight * (1 + self.reps / 30)


@dataclass
class WorkoutSession:
    """Represents a complete workout session."""
    date: str
    workout_type: str  # e.g. "Push", "Pull", "Legs"
    sets: List[WorkoutSet] = field(default_factory=list)
    duration_minutes: int = 0
    notes: str = ""

    @property
    def total_volume(self) -> float:
        return sum(s.volume for s in self.sets)

    @property
    def exercises(self) -> List[str]:
        return list(dict.fromkeys(s.exercise for s in self.sets))
