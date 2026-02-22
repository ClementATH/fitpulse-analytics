"""
Workout data ingester - loads workout JSON into staging tables.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List

from src.ingestion.base_ingester import BaseIngester
from src.storage.database import Database

logger = logging.getLogger(__name__)


class WorkoutIngester(BaseIngester):
    """Ingests workout data from JSON files into DuckDB staging."""

    def __init__(self):
        super().__init__("workouts")

    def extract(self) -> List[Dict]:
        """Load all workout JSON files from raw directory."""
        records = []
        for path in sorted(self.raw_dir.glob("*.json")):
            if "body_metrics" in path.name:
                continue
            with open(path) as f:
                data = json.load(f)
            sessions = data.get("sessions", data) if isinstance(data, dict) else data
            for session in sessions:
                workout_type = session.get("workout_type", "")
                duration = session.get("duration_minutes", 0)
                for i, s in enumerate(session.get("sets", []), 1):
                    records.append({
                        "exercise": s["exercise"],
                        "reps": s["reps"],
                        "weight": s["weight"],
                        "rpe": s.get("rpe", 0),
                        "date": s.get("date", session["date"]),
                        "set_number": i,
                        "workout_type": workout_type,
                        "duration_minutes": duration,
                        "notes": s.get("notes", ""),
                    })
        logger.info(f"Extracted {len(records)} workout sets")
        return records

    def load(self, db: Database):
        """Extract and load workout data into staging table."""
        records = self.extract()
        if not records:
            logger.warning("No workout data found")
            return

        with db.connect() as con:
            con.execute("DELETE FROM stg_workout_sets")
            con.executemany(
                """INSERT INTO stg_workout_sets
                   (exercise, reps, weight, rpe, date, set_number,
                    workout_type, duration_minutes, notes)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [(r["exercise"], r["reps"], r["weight"], r["rpe"],
                  r["date"], r["set_number"], r["workout_type"],
                  r["duration_minutes"], r["notes"]) for r in records]
            )
        logger.info(f"Loaded {len(records)} rows into stg_workout_sets")
