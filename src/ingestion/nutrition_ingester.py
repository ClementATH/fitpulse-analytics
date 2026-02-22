"""
Nutrition data ingester - pulls from USDA FoodData Central API and loads meal logs.
"""

import json
import logging
from typing import Dict, List

from src.ingestion.base_ingester import BaseIngester
from src.storage.database import Database
from config.settings import USDA_API_BASE, USDA_API_KEY

logger = logging.getLogger(__name__)


class NutritionIngester(BaseIngester):
    """Ingests nutrition data from USDA API and local meal logs."""

    def __init__(self):
        super().__init__("nutrition")

    def extract_foods(self, search_terms: List[str] = None) -> List[Dict]:
        """Fetch food data from USDA API or cache."""
        cached = self.load_raw("foods.json")
        if cached:
            logger.info(f"Using cached food data ({len(cached)} foods)")
            return cached

        if not USDA_API_KEY:
            logger.info("No USDA API key - using seed data only")
            return []

        foods = []
        terms = search_terms or [
            "chicken breast", "brown rice", "broccoli", "eggs",
            "oats", "banana", "sweet potato", "salmon",
            "greek yogurt", "almonds", "whey protein", "avocado",
        ]

        for term in terms:
            data = self.api_request(
                f"{USDA_API_BASE}/foods/search",
                params={"api_key": USDA_API_KEY, "query": term, "pageSize": 3}
            )
            if not data:
                continue
            for item in data.get("foods", [])[:1]:
                nutrients = {n["nutrientName"]: n["value"]
                             for n in item.get("foodNutrients", [])}
                foods.append({
                    "food_id": str(item.get("fdcId", "")),
                    "name": item.get("description", term).title(),
                    "calories_per_100g": nutrients.get("Energy", 0),
                    "protein_per_100g": nutrients.get("Protein", 0),
                    "carbs_per_100g": nutrients.get("Carbohydrate, by difference", 0),
                    "fat_per_100g": nutrients.get("Total lipid (fat)", 0),
                    "category": item.get("foodCategory", ""),
                    "source": "usda",
                })

        if foods:
            self.save_raw(foods, "foods.json")
        logger.info(f"Extracted {len(foods)} foods from USDA API")
        return foods

    def extract_meals(self) -> List[Dict]:
        """Load meal log data from raw JSON files."""
        records = []
        for path in sorted(self.raw_dir.glob("meal_log*.json")):
            with open(path) as f:
                data = json.load(f)
            records.extend(data if isinstance(data, list) else data.get("meals", []))
        logger.info(f"Extracted {len(records)} meal entries")
        return records

    def extract(self) -> List[Dict]:
        """Extract both foods and meals."""
        return self.extract_foods()

    def load(self, db: Database):
        """Load food and meal data into staging tables."""
        foods = self.extract_foods()
        meals = self.extract_meals()

        with db.connect() as con:
            if foods:
                con.execute("DELETE FROM stg_foods")
                con.executemany(
                    """INSERT INTO stg_foods
                       (food_id, name, calories_per_100g, protein_per_100g,
                        carbs_per_100g, fat_per_100g, category, source)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    [(f["food_id"], f["name"], f["calories_per_100g"],
                      f["protein_per_100g"], f["carbs_per_100g"],
                      f["fat_per_100g"], f["category"], f["source"]) for f in foods]
                )
                logger.info(f"Loaded {len(foods)} rows into stg_foods")

            if meals:
                con.execute("DELETE FROM stg_meal_log")
                con.executemany(
                    """INSERT INTO stg_meal_log
                       (date, meal_type, food_name, serving_grams,
                        calories, protein, carbs, fat)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    [(m["date"], m["meal_type"], m["food_name"],
                      m["serving_grams"], m["calories"], m["protein"],
                      m["carbs"], m["fat"]) for m in meals]
                )
                logger.info(f"Loaded {len(meals)} rows into stg_meal_log")
