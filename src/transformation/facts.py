"""
Build fact tables from staging + dimension data.
"""

import logging
from src.storage.database import Database

logger = logging.getLogger(__name__)


def build_fact_workout_set(db: Database):
    """Build fact_workout_set with surrogate keys and calculated metrics."""
    with db.connect() as con:
        con.execute("DELETE FROM fact_workout_set")
        con.execute("""
            INSERT INTO fact_workout_set
                (date_key, exercise_key, set_number, reps, weight,
                 rpe, volume, estimated_1rm, workout_type)
            SELECT
                CAST(strftime(s.date, '%Y%m%d') AS INTEGER) AS date_key,
                d.exercise_key,
                s.set_number,
                s.reps,
                s.weight,
                s.rpe,
                s.reps * s.weight AS volume,
                CASE
                    WHEN s.reps = 1 THEN s.weight
                    ELSE s.weight * (1 + s.reps / 30.0)
                END AS estimated_1rm,
                s.workout_type
            FROM stg_workout_sets s
            JOIN dim_exercise d ON LOWER(s.exercise) = LOWER(d.exercise_name)
            JOIN dim_date dd ON dd.date_key = CAST(strftime(s.date, '%Y%m%d') AS INTEGER)
        """)
        count = con.execute("SELECT count(*) FROM fact_workout_set").fetchone()[0]
    logger.info(f"Built fact_workout_set: {count} rows")


def build_fact_meal_log(db: Database):
    """Build fact_meal_log with surrogate keys."""
    with db.connect() as con:
        con.execute("DELETE FROM fact_meal_log")
        con.execute("""
            INSERT INTO fact_meal_log
                (date_key, food_key, meal_type, serving_grams,
                 calories, protein, carbs, fat)
            SELECT
                CAST(strftime(m.date, '%Y%m%d') AS INTEGER) AS date_key,
                f.food_key,
                m.meal_type,
                m.serving_grams,
                m.calories,
                m.protein,
                m.carbs,
                m.fat
            FROM stg_meal_log m
            JOIN dim_food f ON LOWER(m.food_name) = LOWER(f.food_name)
            JOIN dim_date dd ON dd.date_key = CAST(strftime(m.date, '%Y%m%d') AS INTEGER)
        """)
        count = con.execute("SELECT count(*) FROM fact_meal_log").fetchone()[0]
    logger.info(f"Built fact_meal_log: {count} rows")


def build_fact_youtube_daily(db: Database):
    """Build fact_youtube_daily with engagement rate."""
    with db.connect() as con:
        con.execute("DELETE FROM fact_youtube_daily")
        con.execute("""
            INSERT INTO fact_youtube_daily
                (date_key, video_key, views, likes, comments, shares, engagement_rate)
            SELECT
                CAST(strftime(s.date, '%Y%m%d') AS INTEGER) AS date_key,
                v.video_key,
                s.views,
                s.likes,
                s.comments,
                s.shares,
                CASE WHEN s.views > 0
                     THEN (s.likes + s.comments + s.shares)::DOUBLE / s.views
                     ELSE 0 END AS engagement_rate
            FROM stg_youtube_daily s
            JOIN dim_youtube_video v ON s.video_id = v.video_id
            JOIN dim_date dd ON dd.date_key = CAST(strftime(s.date, '%Y%m%d') AS INTEGER)
        """)
        count = con.execute("SELECT count(*) FROM fact_youtube_daily").fetchone()[0]
    logger.info(f"Built fact_youtube_daily: {count} rows")


def build_fact_body_metrics(db: Database):
    """Build fact_body_metrics."""
    with db.connect() as con:
        con.execute("DELETE FROM fact_body_metrics")
        con.execute("""
            INSERT INTO fact_body_metrics (date_key, weight_kg, sleep_hours, steps)
            SELECT
                CAST(strftime(s.date, '%Y%m%d') AS INTEGER),
                s.weight_kg,
                s.sleep_hours,
                s.steps
            FROM stg_body_metrics s
            JOIN dim_date dd ON dd.date_key = CAST(strftime(s.date, '%Y%m%d') AS INTEGER)
        """)
        count = con.execute("SELECT count(*) FROM fact_body_metrics").fetchone()[0]
    logger.info(f"Built fact_body_metrics: {count} rows")


def build_all_facts(db: Database):
    """Build all fact tables."""
    build_fact_workout_set(db)
    build_fact_meal_log(db)
    build_fact_youtube_daily(db)
    build_fact_body_metrics(db)
    logger.info("All fact tables built")
