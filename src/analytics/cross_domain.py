"""
Cross-domain analytics - correlations between workouts, content, and nutrition.
"""

import pandas as pd
from src.storage.database import Database


def get_training_vs_content(db: Database) -> pd.DataFrame:
    """Get combined daily view: training, content, nutrition, body metrics."""
    return db.query_df("""
        SELECT * FROM v_training_vs_content
        ORDER BY full_date
    """)


def get_workout_content_correlation(db: Database) -> pd.DataFrame:
    """Does posting workout content correlate with training performance?"""
    return db.query_df("""
        SELECT
            CASE WHEN y.video_count > 0 THEN 'Posted Video' ELSE 'No Video' END AS posted_content,
            COUNT(DISTINCT dd.full_date) AS days,
            AVG(w.daily_volume) AS avg_training_volume,
            AVG(w.max_weight) AS avg_max_weight
        FROM dim_date dd
        JOIN (
            SELECT date_key, SUM(volume) AS daily_volume, MAX(weight) AS max_weight
            FROM fact_workout_set GROUP BY date_key
        ) w ON dd.date_key = w.date_key
        LEFT JOIN (
            SELECT date_key, COUNT(*) AS video_count
            FROM fact_youtube_daily WHERE views > 0 GROUP BY date_key
        ) y ON dd.date_key = y.date_key
        GROUP BY posted_content
    """)


def get_nutrition_performance_link(db: Database) -> pd.DataFrame:
    """Does higher protein intake correlate with better training volume?"""
    return db.query_df("""
        SELECT
            CASE
                WHEN n.total_protein >= 150 THEN 'High Protein (150g+)'
                WHEN n.total_protein >= 100 THEN 'Medium Protein (100-150g)'
                ELSE 'Low Protein (<100g)'
            END AS protein_bucket,
            COUNT(*) AS days,
            AVG(w.daily_volume) AS avg_training_volume,
            AVG(n.total_protein) AS avg_protein
        FROM (
            SELECT date_key, SUM(volume) AS daily_volume
            FROM fact_workout_set GROUP BY date_key
        ) w
        JOIN (
            SELECT CAST(strftime(full_date, '%Y%m%d') AS INTEGER) AS date_key,
                   total_protein
            FROM v_daily_nutrition
        ) n ON w.date_key = n.date_key
        GROUP BY protein_bucket
        ORDER BY avg_protein
    """)


def get_sleep_performance_link(db: Database) -> pd.DataFrame:
    """Does sleep quality correlate with training performance?"""
    return db.query_df("""
        SELECT
            CASE
                WHEN b.sleep_hours >= 8 THEN '8+ hours'
                WHEN b.sleep_hours >= 7 THEN '7-8 hours'
                WHEN b.sleep_hours >= 6 THEN '6-7 hours'
                ELSE '<6 hours'
            END AS sleep_bucket,
            COUNT(*) AS days,
            AVG(w.daily_volume) AS avg_training_volume,
            AVG(b.sleep_hours) AS avg_sleep
        FROM fact_body_metrics b
        JOIN (
            SELECT date_key, SUM(volume) AS daily_volume
            FROM fact_workout_set GROUP BY date_key
        ) w ON b.date_key = w.date_key
        WHERE b.sleep_hours > 0
        GROUP BY sleep_bucket
        ORDER BY avg_sleep
    """)


def get_weekly_overview(db: Database) -> pd.DataFrame:
    """Weekly aggregated cross-domain summary."""
    return db.query_df("""
        SELECT
            dd.year,
            dd.week_number,
            MIN(dd.full_date) AS week_start,
            SUM(CASE WHEN w.daily_volume > 0 THEN 1 ELSE 0 END) AS training_days,
            AVG(w.daily_volume) AS avg_daily_volume,
            AVG(n.total_calories) AS avg_daily_calories,
            AVG(n.total_protein) AS avg_daily_protein,
            AVG(y.total_views) AS avg_daily_views,
            AVG(b.sleep_hours) AS avg_sleep,
            AVG(b.weight_kg) AS avg_weight
        FROM dim_date dd
        LEFT JOIN (
            SELECT date_key, SUM(volume) AS daily_volume
            FROM fact_workout_set GROUP BY date_key
        ) w ON dd.date_key = w.date_key
        LEFT JOIN (
            SELECT CAST(strftime(full_date, '%Y%m%d') AS INTEGER) AS date_key,
                   total_calories, total_protein
            FROM v_daily_nutrition
        ) n ON dd.date_key = n.date_key
        LEFT JOIN (
            SELECT date_key, SUM(views) AS total_views
            FROM fact_youtube_daily GROUP BY date_key
        ) y ON dd.date_key = y.date_key
        LEFT JOIN fact_body_metrics b ON dd.date_key = b.date_key
        WHERE w.date_key IS NOT NULL
           OR n.date_key IS NOT NULL
           OR y.date_key IS NOT NULL
        GROUP BY dd.year, dd.week_number
        ORDER BY week_start
    """)
