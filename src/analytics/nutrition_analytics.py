"""
Nutrition analytics queries.
"""

import pandas as pd
from src.storage.database import Database


def get_daily_macros(db: Database) -> pd.DataFrame:
    """Get daily macro breakdown."""
    return db.query_df("""
        SELECT * FROM v_daily_nutrition
        ORDER BY full_date
    """)


def get_macro_averages(db: Database) -> pd.DataFrame:
    """Get average daily macros."""
    return db.query_df("""
        SELECT
            AVG(total_calories) AS avg_calories,
            AVG(total_protein) AS avg_protein,
            AVG(total_carbs) AS avg_carbs,
            AVG(total_fat) AS avg_fat,
            MIN(total_calories) AS min_calories,
            MAX(total_calories) AS max_calories
        FROM v_daily_nutrition
    """)


def get_meal_distribution(db: Database) -> pd.DataFrame:
    """Get calorie distribution by meal type."""
    return db.query_df("""
        SELECT
            meal_type,
            COUNT(*) AS entries,
            AVG(calories) AS avg_calories,
            AVG(protein) AS avg_protein,
            SUM(calories) AS total_calories
        FROM fact_meal_log
        GROUP BY meal_type
        ORDER BY
            CASE meal_type
                WHEN 'breakfast' THEN 1
                WHEN 'lunch' THEN 2
                WHEN 'dinner' THEN 3
                WHEN 'snack' THEN 4
            END
    """)


def get_top_protein_foods(db: Database, limit: int = 10) -> pd.DataFrame:
    """Get most frequently eaten high-protein foods."""
    return db.query_df(f"""
        SELECT
            f.food_name,
            COUNT(*) AS times_eaten,
            AVG(m.protein) AS avg_protein_per_serving,
            AVG(m.calories) AS avg_calories_per_serving
        FROM fact_meal_log m
        JOIN dim_food f ON m.food_key = f.food_key
        GROUP BY f.food_name
        ORDER BY avg_protein_per_serving DESC
        LIMIT {limit}
    """)


def get_protein_per_kg(db: Database) -> pd.DataFrame:
    """Get daily protein intake relative to body weight."""
    return db.query_df("""
        SELECT
            dd.full_date,
            n.total_protein,
            b.weight_kg,
            CASE WHEN b.weight_kg > 0
                 THEN n.total_protein / b.weight_kg
                 ELSE NULL END AS protein_per_kg
        FROM v_daily_nutrition n
        JOIN dim_date dd ON dd.full_date = n.full_date
        LEFT JOIN fact_body_metrics b ON b.date_key = dd.date_key
        WHERE n.total_protein > 0
        ORDER BY dd.full_date
    """)
