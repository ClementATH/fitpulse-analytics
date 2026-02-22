"""Nutrition data models."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Food:
    """Represents a food item with nutritional info."""
    food_id: str
    name: str
    calories_per_100g: float
    protein_per_100g: float
    carbs_per_100g: float
    fat_per_100g: float
    category: str = ""
    source: str = ""  # "usda" or "manual"


@dataclass
class MealEntry:
    """Represents a single food item consumed in a meal."""
    date: str
    meal_type: str  # "breakfast", "lunch", "dinner", "snack"
    food_name: str
    serving_grams: float
    calories: float
    protein: float
    carbs: float
    fat: float
