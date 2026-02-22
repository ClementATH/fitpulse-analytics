"""
Exercise data ingester - pulls from Wger API (no auth needed).
"""

import logging
from typing import Dict, List

from src.ingestion.base_ingester import BaseIngester
from src.storage.database import Database
from config.settings import WGER_API_BASE

logger = logging.getLogger(__name__)

# Wger category ID → name mapping
WGER_CATEGORIES = {
    8: "Arms", 9: "Legs", 10: "Abs", 11: "Chest",
    12: "Back", 13: "Shoulders", 14: "Calves", 15: "Cardio",
}

WGER_MUSCLES = {
    1: "Biceps", 2: "Deltoids", 3: "Chest", 4: "Triceps",
    5: "Abs", 6: "Calves", 7: "Glutes", 8: "Hamstrings",
    9: "Lats", 10: "Quadriceps", 11: "Obliques", 12: "Soleus",
    13: "Traps", 14: "Lower back", 15: "Brachialis",
}

WGER_EQUIPMENT = {
    1: "Barbell", 2: "SZ-Bar", 3: "Dumbbell", 4: "Gym mat",
    5: "Swiss Ball", 6: "Pull-up bar", 7: "None (bodyweight)",
    8: "Bench", 9: "Incline bench", 10: "Kettlebell",
}


class ExerciseIngester(BaseIngester):
    """Ingests exercise data from the Wger REST API."""

    def __init__(self):
        super().__init__("exercises")

    def extract(self) -> List[Dict]:
        """Fetch exercises from Wger API."""
        cached = self.load_raw("exercises.json")
        if cached:
            logger.info(f"Using cached exercise data ({len(cached)} exercises)")
            return cached

        exercises = []
        url = f"{WGER_API_BASE}/exercise/"
        params = {"language": 2, "format": "json", "limit": 100, "offset": 0}

        while url:
            data = self.api_request(url, params)
            if not data:
                break
            for ex in data.get("results", []):
                muscles = [WGER_MUSCLES.get(m, str(m)) for m in ex.get("muscles", [])]
                sec_muscles = [WGER_MUSCLES.get(m, str(m)) for m in ex.get("muscles_secondary", [])]
                equip = [WGER_EQUIPMENT.get(e, str(e)) for e in ex.get("equipment", [])]
                exercises.append({
                    "exercise_id": ex["id"],
                    "name": ex.get("name", "").strip() or f"Exercise {ex['id']}",
                    "category": WGER_CATEGORIES.get(ex.get("category", 0), ""),
                    "primary_muscles": ", ".join(muscles),
                    "secondary_muscles": ", ".join(sec_muscles),
                    "equipment": ", ".join(equip),
                    "description": (ex.get("description") or "")[:500],
                })
            url = data.get("next")
            params = None  # next URL includes params

        if exercises:
            self.save_raw(exercises, "exercises.json")
        logger.info(f"Extracted {len(exercises)} exercises from Wger API")
        return exercises

    def load(self, db: Database):
        """Extract and load exercise data into staging table."""
        records = self.extract()
        if not records:
            logger.warning("No exercise data extracted")
            return

        with db.connect() as con:
            con.execute("DELETE FROM stg_exercises")
            con.executemany(
                """INSERT INTO stg_exercises
                   (exercise_id, name, category, primary_muscles,
                    secondary_muscles, equipment, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                [(r["exercise_id"], r["name"], r["category"],
                  r["primary_muscles"], r["secondary_muscles"],
                  r["equipment"], r["description"]) for r in records]
            )
        logger.info(f"Loaded {len(records)} rows into stg_exercises")
