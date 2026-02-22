-- FitPulse Analytics - Star Schema DDL
-- DuckDB columnar OLAP database

-- ============================================================
-- STAGING TABLES (raw data landing zone)
-- ============================================================

CREATE TABLE IF NOT EXISTS stg_workout_sets (
    exercise        VARCHAR NOT NULL,
    reps            INTEGER NOT NULL,
    weight          DOUBLE NOT NULL,
    rpe             DOUBLE,
    date            DATE NOT NULL,
    set_number      INTEGER DEFAULT 0,
    workout_type    VARCHAR,
    duration_minutes INTEGER,
    notes           VARCHAR DEFAULT '',
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS stg_exercises (
    exercise_id     INTEGER,
    name            VARCHAR NOT NULL,
    category        VARCHAR,
    primary_muscles VARCHAR,
    secondary_muscles VARCHAR,
    equipment       VARCHAR,
    description     VARCHAR,
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS stg_foods (
    food_id         VARCHAR,
    name            VARCHAR NOT NULL,
    calories_per_100g DOUBLE,
    protein_per_100g  DOUBLE,
    carbs_per_100g    DOUBLE,
    fat_per_100g      DOUBLE,
    category        VARCHAR,
    source          VARCHAR,
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS stg_meal_log (
    date            DATE NOT NULL,
    meal_type       VARCHAR NOT NULL,
    food_name       VARCHAR NOT NULL,
    serving_grams   DOUBLE,
    calories        DOUBLE,
    protein         DOUBLE,
    carbs           DOUBLE,
    fat             DOUBLE,
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS stg_youtube_videos (
    video_id        VARCHAR NOT NULL,
    title           VARCHAR,
    published_at    DATE,
    description     VARCHAR,
    tags            VARCHAR,
    duration_seconds INTEGER,
    topic           VARCHAR,
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS stg_youtube_daily (
    video_id        VARCHAR NOT NULL,
    date            DATE NOT NULL,
    views           INTEGER DEFAULT 0,
    likes           INTEGER DEFAULT 0,
    comments        INTEGER DEFAULT 0,
    shares          INTEGER DEFAULT 0,
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

CREATE TABLE IF NOT EXISTS stg_body_metrics (
    date            DATE NOT NULL,
    weight_kg       DOUBLE,
    sleep_hours     DOUBLE,
    steps           INTEGER,
    loaded_at       TIMESTAMP DEFAULT current_timestamp
);

-- ============================================================
-- DIMENSION TABLES
-- ============================================================

CREATE TABLE IF NOT EXISTS dim_date (
    date_key        INTEGER PRIMARY KEY,  -- YYYYMMDD
    full_date       DATE NOT NULL,
    year            INTEGER,
    month           INTEGER,
    day             INTEGER,
    day_of_week     INTEGER,  -- 0=Monday
    day_name        VARCHAR,
    month_name      VARCHAR,
    week_number     INTEGER,
    is_weekend      BOOLEAN
);

CREATE TABLE IF NOT EXISTS dim_exercise (
    exercise_key    INTEGER PRIMARY KEY,  -- surrogate key
    exercise_name   VARCHAR NOT NULL,
    category        VARCHAR,
    primary_muscles VARCHAR,
    secondary_muscles VARCHAR,
    equipment       VARCHAR,
    description     VARCHAR,
    source          VARCHAR DEFAULT 'workout_log'  -- 'workout_log' or 'wger_api'
);

CREATE SEQUENCE IF NOT EXISTS seq_exercise START 1;

CREATE TABLE IF NOT EXISTS dim_muscle (
    muscle_key      INTEGER PRIMARY KEY,
    muscle_name     VARCHAR NOT NULL,
    muscle_group    VARCHAR  -- e.g. "Upper Body", "Lower Body", "Core"
);

CREATE SEQUENCE IF NOT EXISTS seq_muscle START 1;

CREATE TABLE IF NOT EXISTS dim_food (
    food_key        INTEGER PRIMARY KEY,  -- surrogate key
    food_id         VARCHAR,
    food_name       VARCHAR NOT NULL,
    calories_per_100g DOUBLE,
    protein_per_100g  DOUBLE,
    carbs_per_100g    DOUBLE,
    fat_per_100g      DOUBLE,
    category        VARCHAR,
    source          VARCHAR
);

CREATE SEQUENCE IF NOT EXISTS seq_food START 1;

CREATE TABLE IF NOT EXISTS dim_youtube_video (
    video_key       INTEGER PRIMARY KEY,  -- surrogate key
    video_id        VARCHAR NOT NULL,
    title           VARCHAR,
    published_at    DATE,
    duration_seconds INTEGER,
    topic           VARCHAR,
    tags            VARCHAR
);

CREATE SEQUENCE IF NOT EXISTS seq_video START 1;

CREATE TABLE IF NOT EXISTS dim_content_topic (
    topic_key       INTEGER PRIMARY KEY,
    topic_name      VARCHAR NOT NULL,
    description     VARCHAR
);

-- ============================================================
-- FACT TABLES
-- ============================================================

CREATE TABLE IF NOT EXISTS fact_workout_set (
    date_key        INTEGER NOT NULL,
    exercise_key    INTEGER NOT NULL,
    set_number      INTEGER,
    reps            INTEGER NOT NULL,
    weight          DOUBLE NOT NULL,
    rpe             DOUBLE,
    volume          DOUBLE,       -- reps * weight
    estimated_1rm   DOUBLE,       -- Epley formula
    workout_type    VARCHAR,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (exercise_key) REFERENCES dim_exercise(exercise_key)
);

CREATE TABLE IF NOT EXISTS fact_meal_log (
    date_key        INTEGER NOT NULL,
    food_key        INTEGER NOT NULL,
    meal_type       VARCHAR NOT NULL,
    serving_grams   DOUBLE,
    calories        DOUBLE,
    protein         DOUBLE,
    carbs           DOUBLE,
    fat             DOUBLE,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (food_key) REFERENCES dim_food(food_key)
);

CREATE TABLE IF NOT EXISTS fact_youtube_daily (
    date_key        INTEGER NOT NULL,
    video_key       INTEGER NOT NULL,
    views           INTEGER DEFAULT 0,
    likes           INTEGER DEFAULT 0,
    comments        INTEGER DEFAULT 0,
    shares          INTEGER DEFAULT 0,
    engagement_rate DOUBLE DEFAULT 0.0,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    FOREIGN KEY (video_key) REFERENCES dim_youtube_video(video_key)
);

CREATE TABLE IF NOT EXISTS fact_body_metrics (
    date_key        INTEGER NOT NULL,
    weight_kg       DOUBLE,
    sleep_hours     DOUBLE,
    steps           INTEGER,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);
