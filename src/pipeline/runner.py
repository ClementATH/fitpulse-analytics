"""
Pipeline runner - CLI interface for running ETL stages.

Usage:
    python -m src.pipeline.runner --stage all
    python -m src.pipeline.runner --stage ingest
    python -m src.pipeline.runner --stage transform
    python -m src.pipeline.runner --stage analytics
"""

import argparse
import logging
import sys
import time

from config.settings import DB_PATH
from src.storage.database import Database
from src.ingestion.workout_ingester import WorkoutIngester
from src.ingestion.exercise_ingester import ExerciseIngester
from src.ingestion.nutrition_ingester import NutritionIngester
from src.ingestion.youtube_ingester import YouTubeIngester
from src.transformation.staging import clean_staging
from src.transformation.dimensions import build_all_dimensions
from src.transformation.facts import build_all_facts
from src.transformation.metrics import build_metrics_views

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def load_body_metrics(db: Database):
    """Load body metrics from seed data."""
    import json
    from config.settings import RAW_DATA_DIR

    metrics_path = RAW_DATA_DIR / "workouts" / "body_metrics.json"
    if not metrics_path.exists():
        logger.info("No body metrics file found, skipping")
        return

    with open(metrics_path) as f:
        metrics = json.load(f)

    with db.connect() as con:
        con.execute("DELETE FROM stg_body_metrics")
        con.executemany(
            "INSERT INTO stg_body_metrics (date, weight_kg, sleep_hours, steps) VALUES (?, ?, ?, ?)",
            [(m["date"], m["weight_kg"], m["sleep_hours"], m["steps"]) for m in metrics]
        )
    logger.info(f"Loaded {len(metrics)} rows into stg_body_metrics")


def run_ingest(db: Database):
    """Run all ingesters."""
    logger.info("=== INGESTION STAGE ===")
    WorkoutIngester().load(db)
    ExerciseIngester().load(db)
    NutritionIngester().load(db)
    YouTubeIngester().load(db)
    load_body_metrics(db)
    logger.info("Ingestion complete")


def run_transform(db: Database):
    """Run all transformations."""
    logger.info("=== TRANSFORMATION STAGE ===")
    clean_staging(db)
    build_all_dimensions(db)
    build_all_facts(db)
    logger.info("Transformation complete")


def run_analytics(db: Database):
    """Create analytics views."""
    logger.info("=== ANALYTICS STAGE ===")
    build_metrics_views(db)
    logger.info("Analytics views created")


def run_pipeline(stage: str = "all"):
    """Run the full pipeline or a specific stage."""
    start = time.time()
    db = Database()

    logger.info(f"FitPulse Analytics Pipeline - Stage: {stage}")
    logger.info(f"Database: {DB_PATH}")

    # Always init schema
    db.init_schema()

    if stage in ("ingest", "all"):
        run_ingest(db)
    if stage in ("transform", "all"):
        run_transform(db)
    if stage in ("analytics", "all"):
        run_analytics(db)

    elapsed = time.time() - start
    logger.info(f"Pipeline complete in {elapsed:.1f}s")

    # Print summary
    print("\n" + "=" * 50)
    print("PIPELINE SUMMARY")
    print("=" * 50)
    tables = [
        "stg_workout_sets", "stg_exercises", "stg_foods", "stg_meal_log",
        "stg_youtube_videos", "stg_youtube_daily", "stg_body_metrics",
        "dim_date", "dim_exercise", "dim_muscle", "dim_food",
        "dim_youtube_video", "dim_content_topic",
        "fact_workout_set", "fact_meal_log", "fact_youtube_daily", "fact_body_metrics",
    ]
    for table in tables:
        try:
            count = db.row_count(table)
            print(f"  {table:30s} {count:>8,} rows")
        except Exception:
            print(f"  {table:30s}     empty")
    print("=" * 50)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FitPulse Analytics Pipeline")
    parser.add_argument("--stage", choices=["ingest", "transform", "analytics", "all"],
                        default="all", help="Pipeline stage to run")
    args = parser.parse_args()
    run_pipeline(args.stage)
