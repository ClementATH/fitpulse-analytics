"""
Build dimension tables from staging data.
"""

import logging
from src.storage.database import Database

logger = logging.getLogger(__name__)


def build_dim_date(db: Database):
    """Build dim_date spanning all dates in the dataset."""
    with db.connect() as con:
        con.execute("DELETE FROM dim_date")
        con.execute("""
            INSERT INTO dim_date
            WITH all_dates AS (
                SELECT DISTINCT date AS d FROM stg_workout_sets
                UNION
                SELECT DISTINCT date FROM stg_meal_log
                UNION
                SELECT DISTINCT date FROM stg_youtube_daily
                UNION
                SELECT DISTINCT date FROM stg_body_metrics
                UNION
                SELECT DISTINCT published_at FROM stg_youtube_videos
                WHERE published_at IS NOT NULL
            ),
            date_range AS (
                SELECT UNNEST(generate_series(
                    COALESCE((SELECT MIN(d) FROM all_dates), CURRENT_DATE - INTERVAL '90 days'),
                    COALESCE((SELECT MAX(d) FROM all_dates), CURRENT_DATE),
                    INTERVAL '1 day'
                ))::DATE AS full_date
            )
            SELECT
                CAST(strftime(full_date, '%Y%m%d') AS INTEGER) AS date_key,
                full_date,
                EXTRACT(YEAR FROM full_date)::INTEGER AS year,
                EXTRACT(MONTH FROM full_date)::INTEGER AS month,
                EXTRACT(DAY FROM full_date)::INTEGER AS day,
                EXTRACT(DOW FROM full_date)::INTEGER AS day_of_week,
                dayname(full_date) AS day_name,
                monthname(full_date) AS month_name,
                EXTRACT(WEEK FROM full_date)::INTEGER AS week_number,
                EXTRACT(DOW FROM full_date) IN (0, 6) AS is_weekend
            FROM date_range
        """)
        count = con.execute("SELECT count(*) FROM dim_date").fetchone()[0]
    logger.info(f"Built dim_date: {count} rows")


def build_dim_exercise(db: Database):
    """Build dim_exercise from workout logs and Wger API data."""
    with db.connect() as con:
        con.execute("DELETE FROM dim_exercise")
        # Reset sequence
        con.execute("DROP SEQUENCE IF EXISTS seq_exercise")
        con.execute("CREATE SEQUENCE seq_exercise START 1")

        # First insert exercises from workout logs
        con.execute("""
            INSERT INTO dim_exercise (exercise_key, exercise_name, source)
            SELECT
                nextval('seq_exercise'),
                exercise,
                'workout_log'
            FROM (SELECT DISTINCT exercise FROM stg_workout_sets)
        """)

        # Then enrich with Wger API data where names match
        con.execute("""
            UPDATE dim_exercise
            SET
                category = e.category,
                primary_muscles = e.primary_muscles,
                secondary_muscles = e.secondary_muscles,
                equipment = e.equipment,
                description = e.description,
                source = 'wger_api'
            FROM stg_exercises e
            WHERE LOWER(dim_exercise.exercise_name) = LOWER(e.name)
        """)

        # Add any Wger exercises not already in the table
        con.execute("""
            INSERT INTO dim_exercise
                (exercise_key, exercise_name, category, primary_muscles,
                 secondary_muscles, equipment, description, source)
            SELECT
                nextval('seq_exercise'),
                e.name, e.category, e.primary_muscles,
                e.secondary_muscles, e.equipment, e.description, 'wger_api'
            FROM stg_exercises e
            WHERE NOT EXISTS (
                SELECT 1 FROM dim_exercise d
                WHERE LOWER(d.exercise_name) = LOWER(e.name)
            )
            AND e.name != ''
        """)

        count = con.execute("SELECT count(*) FROM dim_exercise").fetchone()[0]
    logger.info(f"Built dim_exercise: {count} rows")


def build_dim_muscle(db: Database):
    """Build dim_muscle from exercise dimension."""
    with db.connect() as con:
        con.execute("DELETE FROM dim_muscle")
        con.execute("DROP SEQUENCE IF EXISTS seq_muscle")
        con.execute("CREATE SEQUENCE seq_muscle START 1")
        con.execute("""
            INSERT INTO dim_muscle (muscle_key, muscle_name, muscle_group)
            WITH muscles AS (
                SELECT DISTINCT TRIM(UNNEST(string_split(primary_muscles, ','))) AS muscle
                FROM dim_exercise
                WHERE primary_muscles != '' AND primary_muscles IS NOT NULL
                UNION
                SELECT DISTINCT TRIM(UNNEST(string_split(secondary_muscles, ','))) AS muscle
                FROM dim_exercise
                WHERE secondary_muscles != '' AND secondary_muscles IS NOT NULL
            )
            SELECT
                nextval('seq_muscle'),
                muscle,
                CASE
                    WHEN muscle IN ('Chest', 'Deltoids', 'Triceps', 'Biceps', 'Brachialis') THEN 'Upper Body'
                    WHEN muscle IN ('Lats', 'Traps', 'Lower back') THEN 'Back'
                    WHEN muscle IN ('Quadriceps', 'Hamstrings', 'Glutes', 'Calves', 'Soleus') THEN 'Lower Body'
                    WHEN muscle IN ('Abs', 'Obliques') THEN 'Core'
                    ELSE 'Other'
                END
            FROM muscles
            WHERE muscle != ''
        """)
        count = con.execute("SELECT count(*) FROM dim_muscle").fetchone()[0]
    logger.info(f"Built dim_muscle: {count} rows")


def build_dim_food(db: Database):
    """Build dim_food from staging foods and meal logs."""
    with db.connect() as con:
        con.execute("DELETE FROM dim_food")
        con.execute("DROP SEQUENCE IF EXISTS seq_food")
        con.execute("CREATE SEQUENCE seq_food START 1")

        # Insert from staged food reference data
        con.execute("""
            INSERT INTO dim_food
                (food_key, food_id, food_name, calories_per_100g,
                 protein_per_100g, carbs_per_100g, fat_per_100g, category, source)
            SELECT
                nextval('seq_food'),
                food_id, name, calories_per_100g,
                protein_per_100g, carbs_per_100g, fat_per_100g, category, source
            FROM stg_foods
        """)

        # Add any foods from meal logs not in the reference table
        con.execute("""
            INSERT INTO dim_food (food_key, food_name, source)
            SELECT nextval('seq_food'), food_name, 'meal_log'
            FROM (SELECT DISTINCT food_name FROM stg_meal_log)
            WHERE food_name NOT IN (SELECT food_name FROM dim_food)
        """)

        count = con.execute("SELECT count(*) FROM dim_food").fetchone()[0]
    logger.info(f"Built dim_food: {count} rows")


def build_dim_youtube_video(db: Database):
    """Build dim_youtube_video from staging data."""
    with db.connect() as con:
        con.execute("DELETE FROM dim_youtube_video")
        con.execute("DROP SEQUENCE IF EXISTS seq_video")
        con.execute("CREATE SEQUENCE seq_video START 1")
        con.execute("""
            INSERT INTO dim_youtube_video
                (video_key, video_id, title, published_at,
                 duration_seconds, topic, tags)
            SELECT
                nextval('seq_video'),
                video_id, title, published_at,
                duration_seconds, topic, tags
            FROM stg_youtube_videos
        """)
        count = con.execute("SELECT count(*) FROM dim_youtube_video").fetchone()[0]
    logger.info(f"Built dim_youtube_video: {count} rows")


def build_dim_content_topic(db: Database):
    """Build dim_content_topic from video topics."""
    with db.connect() as con:
        con.execute("DELETE FROM dim_content_topic")
        topics = {
            1: ("workout", "Training and exercise content"),
            2: ("nutrition", "Diet and meal-related content"),
            3: ("motivation", "Mindset and motivational content"),
            4: ("transformation", "Progress and before/after content"),
            5: ("fitness", "General fitness content"),
        }
        con.executemany(
            "INSERT INTO dim_content_topic (topic_key, topic_name, description) VALUES (?, ?, ?)",
            [(k, v[0], v[1]) for k, v in topics.items()]
        )
    logger.info("Built dim_content_topic: 5 rows")


def build_all_dimensions(db: Database):
    """Build all dimension tables in order."""
    build_dim_date(db)
    build_dim_exercise(db)
    build_dim_muscle(db)
    build_dim_food(db)
    build_dim_youtube_video(db)
    build_dim_content_topic(db)
    logger.info("All dimension tables built")
