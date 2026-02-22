"""
Workout analytics queries.
"""

import pandas as pd
from src.storage.database import Database


def get_personal_records(db: Database) -> pd.DataFrame:
    """Get current PR (max estimated 1RM) for each exercise."""
    return db.query_df("""
        SELECT
            de.exercise_name,
            MAX(f.weight) AS max_weight,
            MAX(f.estimated_1rm) AS estimated_1rm,
            MAX(dd.full_date) AS last_pr_date
        FROM fact_workout_set f
        JOIN dim_exercise de ON f.exercise_key = de.exercise_key
        JOIN dim_date dd ON f.date_key = dd.date_key
        GROUP BY de.exercise_name
        ORDER BY max_weight DESC
    """)


def get_volume_progression(db: Database, exercise: str = None) -> pd.DataFrame:
    """Get weekly volume progression, optionally filtered by exercise."""
    where = ""
    if exercise:
        where = f"WHERE de.exercise_name = '{exercise}'"
    return db.query_df(f"""
        SELECT
            dd.full_date,
            de.exercise_name,
            SUM(f.volume) AS daily_volume,
            SUM(SUM(f.volume)) OVER (
                PARTITION BY de.exercise_name
                ORDER BY dd.full_date
                ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
            ) AS rolling_7d_volume
        FROM fact_workout_set f
        JOIN dim_date dd ON f.date_key = dd.date_key
        JOIN dim_exercise de ON f.exercise_key = de.exercise_key
        {where}
        GROUP BY dd.full_date, de.exercise_name
        ORDER BY dd.full_date
    """)


def get_workout_frequency(db: Database) -> pd.DataFrame:
    """Get workout frequency by day of week."""
    return db.query_df("""
        SELECT
            dd.day_name,
            dd.day_of_week,
            COUNT(DISTINCT dd.full_date) AS workout_days,
            SUM(f.volume) AS total_volume
        FROM fact_workout_set f
        JOIN dim_date dd ON f.date_key = dd.date_key
        GROUP BY dd.day_name, dd.day_of_week
        ORDER BY dd.day_of_week
    """)


def get_exercise_summary(db: Database) -> pd.DataFrame:
    """Get summary stats per exercise."""
    return db.query_df("""
        SELECT
            de.exercise_name,
            de.category,
            de.primary_muscles,
            COUNT(*) AS total_sets,
            COUNT(DISTINCT f.date_key) AS training_days,
            SUM(f.volume) AS total_volume,
            MAX(f.weight) AS max_weight,
            AVG(f.rpe) AS avg_rpe,
            MAX(f.estimated_1rm) AS best_estimated_1rm
        FROM fact_workout_set f
        JOIN dim_exercise de ON f.exercise_key = de.exercise_key
        GROUP BY de.exercise_name, de.category, de.primary_muscles
        ORDER BY total_volume DESC
    """)


def get_pr_timeline(db: Database, exercise: str) -> pd.DataFrame:
    """Get PR progression over time for a specific exercise."""
    return db.query_df(f"""
        SELECT * FROM v_personal_records
        WHERE exercise_name = '{exercise}'
        ORDER BY full_date
    """)
