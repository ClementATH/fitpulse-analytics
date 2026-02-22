"""
Staging transformations - raw data validation and cleaning.
"""

import logging
from src.storage.database import Database

logger = logging.getLogger(__name__)


def clean_staging(db: Database):
    """Apply cleaning transformations to staging tables."""
    with db.connect() as con:
        # Normalize exercise names (title case, trim whitespace)
        con.execute("""
            UPDATE stg_workout_sets
            SET exercise = TRIM(exercise)
            WHERE exercise != TRIM(exercise)
        """)

        # Remove any sets with invalid data
        con.execute("""
            DELETE FROM stg_workout_sets
            WHERE reps <= 0 OR weight < 0
        """)

        # Normalize food names
        con.execute("""
            UPDATE stg_foods
            SET name = TRIM(name)
            WHERE name != TRIM(name)
        """)

        # Clean meal log
        con.execute("""
            DELETE FROM stg_meal_log
            WHERE serving_grams <= 0 OR calories < 0
        """)

    logger.info("Staging tables cleaned")
