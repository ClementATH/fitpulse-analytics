"""
Tests for FitPulse Analytics pipeline.
"""

import json
import tempfile
from pathlib import Path

import duckdb
import pytest

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.storage.database import Database
from src.models.workout import WorkoutSet, WorkoutSession
from src.models.nutrition import Food, MealEntry
from src.models.youtube import YouTubeVideo, YouTubeDailyMetrics
from src.pipeline.seed import generate_workouts, generate_meals, generate_youtube_data, generate_body_metrics


@pytest.fixture
def tmp_db(tmp_path):
    """Create a temporary database for testing."""
    db = Database(db_path=tmp_path / "test.duckdb")
    db.init_schema()
    return db


# ============================================================
# Model tests
# ============================================================

class TestModels:
    def test_workout_set_volume(self):
        ws = WorkoutSet(exercise="Squat", reps=5, weight=225, rpe=8, date="2026-01-01")
        assert ws.volume == 1125

    def test_workout_set_estimated_1rm(self):
        ws = WorkoutSet(exercise="Bench", reps=5, weight=200, rpe=8, date="2026-01-01")
        expected = 200 * (1 + 5 / 30)  # Epley formula
        assert abs(ws.estimated_1rm - expected) < 0.01

    def test_workout_set_1rm_single_rep(self):
        ws = WorkoutSet(exercise="Deadlift", reps=1, weight=400, rpe=10, date="2026-01-01")
        assert ws.estimated_1rm == 400

    def test_workout_session_total_volume(self):
        sets = [
            WorkoutSet("Squat", 5, 225, 8, "2026-01-01"),
            WorkoutSet("Squat", 3, 245, 9, "2026-01-01"),
        ]
        session = WorkoutSession(date="2026-01-01", workout_type="Legs", sets=sets)
        assert session.total_volume == (5 * 225 + 3 * 245)

    def test_workout_session_exercises(self):
        sets = [
            WorkoutSet("Squat", 5, 225, 8, "2026-01-01"),
            WorkoutSet("Leg Press", 10, 300, 7, "2026-01-01"),
            WorkoutSet("Squat", 3, 245, 9, "2026-01-01"),
        ]
        session = WorkoutSession(date="2026-01-01", workout_type="Legs", sets=sets)
        assert session.exercises == ["Squat", "Leg Press"]

    def test_youtube_engagement_rate(self):
        m = YouTubeDailyMetrics("vid_001", "2026-01-01", views=1000, likes=50, comments=10, shares=5)
        assert abs(m.engagement_rate - 0.065) < 0.001

    def test_youtube_engagement_rate_zero_views(self):
        m = YouTubeDailyMetrics("vid_001", "2026-01-01", views=0)
        assert m.engagement_rate == 0.0


# ============================================================
# Seed data tests
# ============================================================

class TestSeedData:
    def test_generate_workouts(self):
        data = generate_workouts()
        assert "sessions" in data
        assert len(data["sessions"]) > 50  # ~74 sessions over 90 days

    def test_workout_sessions_have_sets(self):
        data = generate_workouts()
        for session in data["sessions"]:
            assert len(session["sets"]) > 0
            assert "workout_type" in session

    def test_generate_meals(self):
        meals = generate_meals()
        assert len(meals) > 500  # ~936 entries
        for meal in meals[:10]:
            assert meal["calories"] > 0
            assert meal["protein"] >= 0
            assert meal["meal_type"] in ("breakfast", "lunch", "dinner", "snack")

    def test_generate_youtube_data(self):
        videos, metrics = generate_youtube_data()
        assert len(videos) == 15
        assert len(metrics) > 100

    def test_generate_body_metrics(self):
        metrics = generate_body_metrics()
        assert len(metrics) == 90
        for m in metrics:
            assert 70 <= m["weight_kg"] <= 90
            assert 4 <= m["sleep_hours"] <= 11


# ============================================================
# Database tests
# ============================================================

class TestDatabase:
    def test_schema_creation(self, tmp_db):
        assert tmp_db.table_exists("fact_workout_set")
        assert tmp_db.table_exists("dim_date")
        assert tmp_db.table_exists("dim_exercise")

    def test_insert_and_query(self, tmp_db):
        with tmp_db.connect() as con:
            con.execute("""
                INSERT INTO stg_workout_sets
                (exercise, reps, weight, rpe, date, set_number, workout_type)
                VALUES ('Squat', 5, 225, 8, '2026-01-01', 1, 'Legs')
            """)
        assert tmp_db.row_count("stg_workout_sets") == 1

    def test_query_df(self, tmp_db):
        with tmp_db.connect() as con:
            con.execute("""
                INSERT INTO stg_workout_sets
                (exercise, reps, weight, rpe, date, set_number, workout_type)
                VALUES ('Squat', 5, 225, 8, '2026-01-01', 1, 'Legs')
            """)
        df = tmp_db.query_df("SELECT * FROM stg_workout_sets")
        assert len(df) == 1
        assert df.iloc[0]["exercise"] == "Squat"


# ============================================================
# Integration test: full pipeline
# ============================================================

class TestIntegration:
    def test_full_pipeline_with_seed_data(self, tmp_db, tmp_path):
        """Run the full pipeline using seed data in a temp directory."""
        import config.settings as settings

        # Override data paths
        original_raw = settings.RAW_DATA_DIR
        original_db = settings.DB_PATH
        settings.RAW_DATA_DIR = tmp_path / "raw"
        settings.DB_PATH = tmp_db.db_path

        try:
            # Generate seed data into temp dir
            raw = tmp_path / "raw"
            (raw / "workouts").mkdir(parents=True)
            (raw / "nutrition").mkdir(parents=True)
            (raw / "youtube").mkdir(parents=True)

            workouts = generate_workouts()
            with open(raw / "workouts" / "seed.json", "w") as f:
                json.dump(workouts, f)

            body = generate_body_metrics()
            with open(raw / "workouts" / "body_metrics.json", "w") as f:
                json.dump(body, f)

            meals = generate_meals()
            with open(raw / "nutrition" / "meal_log.json", "w") as f:
                json.dump(meals, f)

            from src.pipeline.seed import FOODS
            with open(raw / "nutrition" / "foods.json", "w") as f:
                json.dump(FOODS, f)

            videos, metrics = generate_youtube_data()
            with open(raw / "youtube" / "videos.json", "w") as f:
                json.dump(videos, f)
            with open(raw / "youtube" / "daily_metrics.json", "w") as f:
                json.dump(metrics, f)

            # Run ingestion
            from src.ingestion.workout_ingester import WorkoutIngester
            from src.ingestion.nutrition_ingester import NutritionIngester
            from src.ingestion.youtube_ingester import YouTubeIngester

            WorkoutIngester().load(tmp_db)
            NutritionIngester().load(tmp_db)
            YouTubeIngester().load(tmp_db)

            # Load body metrics
            with tmp_db.connect() as con:
                con.executemany(
                    "INSERT INTO stg_body_metrics (date, weight_kg, sleep_hours, steps) VALUES (?, ?, ?, ?)",
                    [(m["date"], m["weight_kg"], m["sleep_hours"], m["steps"]) for m in body]
                )

            assert tmp_db.row_count("stg_workout_sets") > 0
            assert tmp_db.row_count("stg_meal_log") > 0
            assert tmp_db.row_count("stg_youtube_daily") > 0

            # Run transformations
            from src.transformation.staging import clean_staging
            from src.transformation.dimensions import build_all_dimensions
            from src.transformation.facts import build_all_facts
            from src.transformation.metrics import build_metrics_views

            clean_staging(tmp_db)
            build_all_dimensions(tmp_db)
            build_all_facts(tmp_db)
            build_metrics_views(tmp_db)

            # Verify all fact tables populated
            assert tmp_db.row_count("fact_workout_set") > 0
            assert tmp_db.row_count("fact_meal_log") > 0
            assert tmp_db.row_count("fact_youtube_daily") > 0
            assert tmp_db.row_count("fact_body_metrics") == 90

            # Verify dimensions
            assert tmp_db.row_count("dim_date") > 0
            assert tmp_db.row_count("dim_exercise") > 0
            assert tmp_db.row_count("dim_food") > 0
            assert tmp_db.row_count("dim_youtube_video") == 15

        finally:
            settings.RAW_DATA_DIR = original_raw
            settings.DB_PATH = original_db
