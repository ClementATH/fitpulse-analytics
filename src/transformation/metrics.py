"""
Analytics views and materialized metrics.
"""

import logging
from src.storage.database import Database

logger = logging.getLogger(__name__)


def build_metrics_views(db: Database):
    """Create analytics views for the dashboard."""
    with db.connect() as con:
        # Weekly workout volume summary
        con.execute("""
            CREATE OR REPLACE VIEW v_weekly_volume AS
            SELECT
                dd.year,
                dd.week_number,
                MIN(dd.full_date) AS week_start,
                de.exercise_name,
                COUNT(*) AS total_sets,
                SUM(f.volume) AS total_volume,
                MAX(f.weight) AS max_weight,
                MAX(f.estimated_1rm) AS max_estimated_1rm,
                AVG(f.rpe) AS avg_rpe
            FROM fact_workout_set f
            JOIN dim_date dd ON f.date_key = dd.date_key
            JOIN dim_exercise de ON f.exercise_key = de.exercise_key
            GROUP BY dd.year, dd.week_number, de.exercise_name
        """)

        # Daily nutrition summary
        con.execute("""
            CREATE OR REPLACE VIEW v_daily_nutrition AS
            SELECT
                dd.full_date,
                dd.day_name,
                COUNT(DISTINCT f.meal_type) AS meals_logged,
                SUM(f.calories) AS total_calories,
                SUM(f.protein) AS total_protein,
                SUM(f.carbs) AS total_carbs,
                SUM(f.fat) AS total_fat,
                SUM(f.protein) * 4 +
                SUM(f.carbs) * 4 +
                SUM(f.fat) * 9 AS calculated_calories
            FROM fact_meal_log f
            JOIN dim_date dd ON f.date_key = dd.date_key
            GROUP BY dd.full_date, dd.day_name
        """)

        # YouTube content performance
        con.execute("""
            CREATE OR REPLACE VIEW v_content_performance AS
            SELECT
                v.title,
                v.topic,
                v.published_at,
                SUM(f.views) AS total_views,
                SUM(f.likes) AS total_likes,
                SUM(f.comments) AS total_comments,
                AVG(f.engagement_rate) AS avg_engagement_rate,
                MAX(f.views) AS peak_daily_views
            FROM fact_youtube_daily f
            JOIN dim_youtube_video v ON f.video_key = v.video_key
            GROUP BY v.title, v.topic, v.published_at
        """)

        # Cross-domain: training days vs content engagement
        con.execute("""
            CREATE OR REPLACE VIEW v_training_vs_content AS
            SELECT
                dd.full_date,
                dd.day_name,
                COALESCE(w.training_volume, 0) AS training_volume,
                COALESCE(w.exercises_done, 0) AS exercises_done,
                COALESCE(y.total_views, 0) AS youtube_views,
                COALESCE(y.total_engagement, 0) AS youtube_engagement,
                COALESCE(n.total_calories, 0) AS calories_consumed,
                COALESCE(n.total_protein, 0) AS protein_consumed,
                COALESCE(b.weight_kg, 0) AS body_weight,
                COALESCE(b.sleep_hours, 0) AS sleep_hours,
                COALESCE(b.steps, 0) AS steps
            FROM dim_date dd
            LEFT JOIN (
                SELECT date_key, SUM(volume) AS training_volume,
                       COUNT(DISTINCT exercise_key) AS exercises_done
                FROM fact_workout_set GROUP BY date_key
            ) w ON dd.date_key = w.date_key
            LEFT JOIN (
                SELECT date_key, SUM(views) AS total_views,
                       SUM(likes + comments + shares) AS total_engagement
                FROM fact_youtube_daily GROUP BY date_key
            ) y ON dd.date_key = y.date_key
            LEFT JOIN (
                SELECT date_key, SUM(calories) AS total_calories,
                       SUM(protein) AS total_protein
                FROM fact_meal_log GROUP BY date_key
            ) n ON dd.date_key = n.date_key
            LEFT JOIN fact_body_metrics b ON dd.date_key = b.date_key
            WHERE w.date_key IS NOT NULL
               OR y.date_key IS NOT NULL
               OR n.date_key IS NOT NULL
               OR b.date_key IS NOT NULL
        """)

        # Personal records over time
        con.execute("""
            CREATE OR REPLACE VIEW v_personal_records AS
            SELECT
                de.exercise_name,
                dd.full_date,
                f.weight,
                f.reps,
                f.estimated_1rm,
                MAX(f.estimated_1rm) OVER (
                    PARTITION BY de.exercise_name
                    ORDER BY dd.full_date
                    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                ) AS running_pr
            FROM fact_workout_set f
            JOIN dim_date dd ON f.date_key = dd.date_key
            JOIN dim_exercise de ON f.exercise_key = de.exercise_key
        """)

    logger.info("Analytics views created")
