"""
Seed data generator - creates 90 days of realistic demo data.
Works out of the box without any API keys.
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

from config.settings import RAW_DATA_DIR, SEED_DAYS, SEED_START_DATE

random.seed(42)  # Reproducible data

# ============================================================
# Workout seed data
# ============================================================

EXERCISES = {
    "Push": [
        ("Bench Press", 60, 100, "Barbell"),
        ("Overhead Press", 40, 65, "Barbell"),
        ("Incline Dumbbell Press", 20, 36, "Dumbbell"),
        ("Tricep Pushdown", 20, 40, "Cable"),
        ("Lateral Raise", 8, 14, "Dumbbell"),
    ],
    "Pull": [
        ("Barbell Row", 60, 90, "Barbell"),
        ("Pull-Up", 0, 15, "Bodyweight"),  # weight = added weight
        ("Face Pull", 15, 25, "Cable"),
        ("Barbell Curl", 20, 35, "Barbell"),
        ("Hammer Curl", 12, 20, "Dumbbell"),
    ],
    "Legs": [
        ("Squat", 80, 130, "Barbell"),
        ("Romanian Deadlift", 70, 110, "Barbell"),
        ("Leg Press", 120, 200, "Machine"),
        ("Leg Curl", 30, 50, "Machine"),
        ("Calf Raise", 40, 70, "Machine"),
    ],
}

# Training schedule: Push/Pull/Legs with 1-2 rest days per week
WEEKLY_SCHEDULE = ["Push", "Pull", "Legs", "rest", "Push", "Pull", "Legs"]


def generate_workouts() -> dict:
    """Generate 90 days of realistic workout data."""
    start = datetime.strptime(SEED_START_DATE, "%Y-%m-%d")
    sessions = []

    for day_offset in range(SEED_DAYS):
        date = start + timedelta(days=day_offset)
        day_type = WEEKLY_SCHEDULE[day_offset % 7]

        if day_type == "rest":
            continue

        # Skip ~10% of training days randomly (life happens)
        if random.random() < 0.10:
            continue

        exercises = EXERCISES[day_type]
        all_sets = []
        week_num = day_offset // 7

        for exercise_name, base_min, base_max, equipment in exercises:
            # Progressive overload: weight increases ~2% per week
            progression = 1 + (week_num * 0.02)
            base_weight = random.uniform(base_min, base_max) * progression

            num_sets = random.choice([3, 4, 4, 5])
            for set_num in range(1, num_sets + 1):
                # Pyramid: weight goes up, reps go down
                weight_factor = 1 + (set_num - 1) * 0.05
                rep_factor = max(0.6, 1 - (set_num - 1) * 0.15)

                weight = round(base_weight * weight_factor / 2.5) * 2.5  # Round to nearest 2.5
                reps = max(1, int(random.randint(6, 12) * rep_factor))
                rpe = min(10, round(6 + set_num * 0.8 + random.uniform(-0.5, 0.5), 1))

                all_sets.append({
                    "exercise": exercise_name,
                    "reps": reps,
                    "weight": weight,
                    "rpe": rpe,
                    "date": date.strftime("%Y-%m-%d"),
                    "set_number": set_num,
                    "notes": "",
                })

        sessions.append({
            "date": date.strftime("%Y-%m-%d"),
            "workout_type": day_type,
            "duration_minutes": random.randint(45, 75),
            "sets": all_sets,
        })

    return {"sessions": sessions}


# ============================================================
# Nutrition seed data
# ============================================================

FOODS = [
    {"food_id": "F001", "name": "Chicken Breast", "calories_per_100g": 165, "protein_per_100g": 31, "carbs_per_100g": 0, "fat_per_100g": 3.6, "category": "Protein", "source": "seed"},
    {"food_id": "F002", "name": "Brown Rice", "calories_per_100g": 123, "protein_per_100g": 2.7, "carbs_per_100g": 25.6, "fat_per_100g": 1, "category": "Carbs", "source": "seed"},
    {"food_id": "F003", "name": "Broccoli", "calories_per_100g": 34, "protein_per_100g": 2.8, "carbs_per_100g": 7, "fat_per_100g": 0.4, "category": "Vegetables", "source": "seed"},
    {"food_id": "F004", "name": "Eggs", "calories_per_100g": 155, "protein_per_100g": 13, "carbs_per_100g": 1.1, "fat_per_100g": 11, "category": "Protein", "source": "seed"},
    {"food_id": "F005", "name": "Oats", "calories_per_100g": 389, "protein_per_100g": 16.9, "carbs_per_100g": 66, "fat_per_100g": 6.9, "category": "Carbs", "source": "seed"},
    {"food_id": "F006", "name": "Banana", "calories_per_100g": 89, "protein_per_100g": 1.1, "carbs_per_100g": 23, "fat_per_100g": 0.3, "category": "Fruit", "source": "seed"},
    {"food_id": "F007", "name": "Sweet Potato", "calories_per_100g": 86, "protein_per_100g": 1.6, "carbs_per_100g": 20, "fat_per_100g": 0.1, "category": "Carbs", "source": "seed"},
    {"food_id": "F008", "name": "Salmon", "calories_per_100g": 208, "protein_per_100g": 20, "carbs_per_100g": 0, "fat_per_100g": 13, "category": "Protein", "source": "seed"},
    {"food_id": "F009", "name": "Greek Yogurt", "calories_per_100g": 97, "protein_per_100g": 9, "carbs_per_100g": 3.6, "fat_per_100g": 5, "category": "Dairy", "source": "seed"},
    {"food_id": "F010", "name": "Almonds", "calories_per_100g": 579, "protein_per_100g": 21, "carbs_per_100g": 22, "fat_per_100g": 50, "category": "Nuts", "source": "seed"},
    {"food_id": "F011", "name": "Whey Protein", "calories_per_100g": 400, "protein_per_100g": 80, "carbs_per_100g": 10, "fat_per_100g": 5, "category": "Supplement", "source": "seed"},
    {"food_id": "F012", "name": "Avocado", "calories_per_100g": 160, "protein_per_100g": 2, "carbs_per_100g": 9, "fat_per_100g": 15, "category": "Fats", "source": "seed"},
    {"food_id": "F013", "name": "White Rice", "calories_per_100g": 130, "protein_per_100g": 2.7, "carbs_per_100g": 28, "fat_per_100g": 0.3, "category": "Carbs", "source": "seed"},
    {"food_id": "F014", "name": "Ground Beef 90/10", "calories_per_100g": 176, "protein_per_100g": 20, "carbs_per_100g": 0, "fat_per_100g": 10, "category": "Protein", "source": "seed"},
    {"food_id": "F015", "name": "Whole Wheat Bread", "calories_per_100g": 247, "protein_per_100g": 13, "carbs_per_100g": 41, "fat_per_100g": 3.4, "category": "Carbs", "source": "seed"},
]

MEAL_TEMPLATES = {
    "breakfast": [
        [("Oats", 80), ("Banana", 120), ("Whey Protein", 30)],
        [("Eggs", 200), ("Whole Wheat Bread", 60), ("Avocado", 50)],
        [("Greek Yogurt", 200), ("Oats", 50), ("Almonds", 20)],
    ],
    "lunch": [
        [("Chicken Breast", 200), ("Brown Rice", 180), ("Broccoli", 150)],
        [("Salmon", 180), ("Sweet Potato", 200), ("Broccoli", 100)],
        [("Ground Beef 90/10", 200), ("White Rice", 200), ("Avocado", 50)],
    ],
    "dinner": [
        [("Chicken Breast", 200), ("Sweet Potato", 200), ("Broccoli", 150)],
        [("Salmon", 200), ("Brown Rice", 150), ("Broccoli", 120)],
        [("Ground Beef 90/10", 180), ("White Rice", 180), ("Avocado", 70)],
    ],
    "snack": [
        [("Whey Protein", 30), ("Banana", 120)],
        [("Greek Yogurt", 150), ("Almonds", 30)],
        [("Almonds", 40), ("Banana", 100)],
    ],
}


def generate_meals() -> list:
    """Generate 90 days of realistic meal data."""
    start = datetime.strptime(SEED_START_DATE, "%Y-%m-%d")
    food_lookup = {f["name"]: f for f in FOODS}
    meals = []

    for day_offset in range(SEED_DAYS):
        date = start + timedelta(days=day_offset)
        date_str = date.strftime("%Y-%m-%d")

        for meal_type, templates in MEAL_TEMPLATES.items():
            # Skip some snacks
            if meal_type == "snack" and random.random() < 0.3:
                continue

            template = random.choice(templates)
            for food_name, base_grams in template:
                # Add some variation to serving sizes
                serving = base_grams * random.uniform(0.8, 1.2)
                food = food_lookup[food_name]
                factor = serving / 100

                meals.append({
                    "date": date_str,
                    "meal_type": meal_type,
                    "food_name": food_name,
                    "serving_grams": round(serving, 1),
                    "calories": round(food["calories_per_100g"] * factor, 1),
                    "protein": round(food["protein_per_100g"] * factor, 1),
                    "carbs": round(food["carbs_per_100g"] * factor, 1),
                    "fat": round(food["fat_per_100g"] * factor, 1),
                })

    return meals


# ============================================================
# YouTube seed data
# ============================================================

VIDEO_TEMPLATES = [
    ("Full Push Day Workout - Chest & Shoulders", "workout", 720),
    ("What I Eat in a Day - 3000 Calorie Bulk", "nutrition", 600),
    ("5 Tips to Increase Your Bench Press", "workout", 480),
    ("Leg Day Destroyed Me - Raw Training Footage", "workout", 900),
    ("My Supplement Stack for 2026", "nutrition", 540),
    ("How I Stay Disciplined - Mindset Talk", "motivation", 660),
    ("Pull Day - Back & Biceps Workout", "workout", 780),
    ("3 Month Transformation Update", "transformation", 420),
    ("High Protein Meal Prep for the Week", "nutrition", 840),
    ("Squat PR Attempt - 265lbs!", "workout", 360),
    ("Why Most Fitness Advice is Wrong", "motivation", 510),
    ("Full Day of Eating - Cutting Phase", "nutrition", 630),
    ("Deadlift Form Check - Common Mistakes", "workout", 450),
    ("My Morning Routine for Gains", "motivation", 540),
    ("Arm Day - Complete Bicep & Tricep Workout", "workout", 690),
]


def generate_youtube_data() -> tuple:
    """Generate YouTube video metadata and daily metrics."""
    start = datetime.strptime(SEED_START_DATE, "%Y-%m-%d")
    videos = []
    daily_metrics = []

    for i, (title, topic, duration) in enumerate(VIDEO_TEMPLATES):
        # Publish videos roughly every 5-7 days
        pub_date = start + timedelta(days=i * random.randint(5, 7))
        video_id = f"vid_{i+1:03d}"

        videos.append({
            "video_id": video_id,
            "title": title,
            "published_at": pub_date.strftime("%Y-%m-%d"),
            "description": f"Welcome back! In this video: {title.lower()}. Like & subscribe!",
            "tags": f"fitness, {topic}, gym, training",
            "duration_seconds": duration,
            "topic": topic,
        })

        # Generate daily metrics from publish date onward
        base_views = random.randint(500, 5000)
        days_since_pub = (start + timedelta(days=SEED_DAYS) - pub_date).days

        for day in range(max(0, days_since_pub)):
            metric_date = pub_date + timedelta(days=day)
            if metric_date > start + timedelta(days=SEED_DAYS):
                break

            # Views decay over time with some randomness
            decay = max(0.05, 1 / (1 + day * 0.15))
            daily_views = max(5, int(base_views * decay * random.uniform(0.5, 1.5)))
            likes = max(0, int(daily_views * random.uniform(0.03, 0.08)))
            comments = max(0, int(daily_views * random.uniform(0.005, 0.02)))
            shares = max(0, int(daily_views * random.uniform(0.002, 0.01)))

            daily_metrics.append({
                "video_id": video_id,
                "date": metric_date.strftime("%Y-%m-%d"),
                "views": daily_views,
                "likes": likes,
                "comments": comments,
                "shares": shares,
            })

    return videos, daily_metrics


# ============================================================
# Body metrics seed data
# ============================================================

def generate_body_metrics() -> list:
    """Generate 90 days of body weight, sleep, and steps."""
    start = datetime.strptime(SEED_START_DATE, "%Y-%m-%d")
    metrics = []
    weight = 82.0  # Starting weight in kg

    for day_offset in range(SEED_DAYS):
        date = start + timedelta(days=day_offset)
        # Gradual weight change with daily fluctuation
        weight += random.uniform(-0.3, 0.2)
        weight = max(78, min(86, weight))

        sleep = round(random.gauss(7.5, 0.8), 1)
        sleep = max(4.5, min(10, sleep))

        steps = int(random.gauss(8000, 2500))
        steps = max(2000, min(18000, steps))

        metrics.append({
            "date": date.strftime("%Y-%m-%d"),
            "weight_kg": round(weight, 1),
            "sleep_hours": sleep,
            "steps": steps,
        })

    return metrics


# ============================================================
# Main: generate all seed data
# ============================================================

def generate_all():
    """Generate all seed data files."""
    print("Generating seed data (90 days)...")

    # Workouts
    workouts = generate_workouts()
    workout_dir = RAW_DATA_DIR / "workouts"
    workout_dir.mkdir(parents=True, exist_ok=True)
    with open(workout_dir / "seed_workouts.json", "w") as f:
        json.dump(workouts, f, indent=2)
    print(f"  Workouts: {len(workouts['sessions'])} sessions")

    # Nutrition
    foods_dir = RAW_DATA_DIR / "nutrition"
    foods_dir.mkdir(parents=True, exist_ok=True)
    with open(foods_dir / "foods.json", "w") as f:
        json.dump(FOODS, f, indent=2)

    meals = generate_meals()
    with open(foods_dir / "meal_log.json", "w") as f:
        json.dump(meals, f, indent=2)
    print(f"  Meals: {len(meals)} entries")

    # YouTube
    videos, daily_metrics = generate_youtube_data()
    yt_dir = RAW_DATA_DIR / "youtube"
    yt_dir.mkdir(parents=True, exist_ok=True)
    with open(yt_dir / "videos.json", "w") as f:
        json.dump(videos, f, indent=2)
    with open(yt_dir / "daily_metrics.json", "w") as f:
        json.dump(daily_metrics, f, indent=2)
    print(f"  Videos: {len(videos)}, Daily metrics: {len(daily_metrics)}")

    # Body metrics
    body_metrics = generate_body_metrics()
    with open(RAW_DATA_DIR / "workouts" / "body_metrics.json", "w") as f:
        json.dump(body_metrics, f, indent=2)
    print(f"  Body metrics: {len(body_metrics)} days")

    # Also copy sample workouts for reference
    sample_src = Path(__file__).parent.parent.parent / "data" / "raw" / "workouts" / "sample_workouts.json"
    if not sample_src.exists():
        # Create a small sample file
        sample = {"sessions": workouts["sessions"][:3]}
        with open(sample_src, "w") as f:
            json.dump(sample, f, indent=2)

    print("Seed data generation complete!")


if __name__ == "__main__":
    generate_all()
