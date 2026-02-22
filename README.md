# FitPulse Analytics

A multi-source data engineering pipeline that transforms fitness, nutrition, and content data into actionable insights through a star schema warehouse and interactive dashboard.

**The story:** Fitness influencer turns data engineer, builds a real pipeline from the data he knows best.

## Architecture

```
DATA SOURCES              INGESTION          STORAGE (DuckDB)        VISUALIZATION
─────────────             ─────────          ────────────────        ─────────────
YouTube Data API v3  ──→  Extract  ──→  Staging Tables (stg_)  ──→  Streamlit App
Wger Exercise API    ──→  Extract  ──→  Dimension Tables (dim_) ──→  4 dashboard pages
USDA Nutrition API   ──→  Extract  ──→  Fact Tables (fact_)    ──→  Plotly charts
Workout Logs (JSON)  ──→  Extract  ──→  Analytics Views (v_)
Seed Data Generator  ──→
```

## Tech Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| Storage | **DuckDB** | Columnar OLAP, window functions, modern analytics |
| Modeling | **Star Schema (Kimball)** | Interview-relevant, clean separation of facts/dims |
| Dashboard | **Streamlit + Plotly** | Deployable, interactive, screenshot-ready |
| Orchestration | **Makefile** | Transparent, zero infrastructure |
| Language | **Python 3.9+** | pandas, numpy, requests |

## Data Model

**Dimensions:** `dim_date`, `dim_exercise` (enriched from Wger API), `dim_muscle`, `dim_food` (from USDA), `dim_youtube_video`, `dim_content_topic`

**Facts:**
- `fact_workout_set` — one set performed (reps, weight, RPE, volume, estimated 1RM)
- `fact_meal_log` — one food item per meal (calories, protein, carbs, fat)
- `fact_youtube_daily` — one video per day (views, likes, comments, engagement rate)
- `fact_body_metrics` — one row per day (weight, sleep, steps)

## Quick Start

```bash
# Clone and setup
git clone https://github.com/ClementATH/fitpulse-analytics.git
cd fitpulse-analytics
make setup

# Generate demo data (works without API keys)
make seed

# Run the full ETL pipeline
make pipeline

# Launch the dashboard
make dashboard
```

The project works **out of the box** with seed data. No API keys required.

## Optional: Live API Data

Create a `.env` file (see `.env.example`):

```bash
# YouTube Data API v3
YOUTUBE_API_KEY=your_key
YOUTUBE_CHANNEL_ID=your_channel_id

# USDA FoodData Central
USDA_API_KEY=your_key
```

The pipeline automatically uses API data when keys are available, falling back to seed data otherwise.

## Dashboard Pages

1. **Workout Dashboard** — PRs, volume progression, training frequency, exercise analysis
2. **Content Performance** — YouTube views, engagement by topic, top-performing videos
3. **Nutrition Tracker** — Daily macros, meal distribution, protein/kg tracking
4. **Cross-Domain Analysis** — Training vs content, nutrition vs performance, sleep correlations

## Key Insights from the Data

- **Sleep → Performance:** 8+ hours sleep correlates with ~14% higher training volume
- **Protein → Volume:** Higher protein intake days show stronger training output
- **Content topics:** Workout content gets the most views, transformation content has the highest engagement

## Project Structure

```
fitpulse-analytics/
├── config/settings.py          # Paths, API endpoints, DB location
├── src/
│   ├── models/                 # Dataclasses (workout, youtube, nutrition, exercise)
│   ├── ingestion/              # Extract layer (base + 4 ingesters)
│   ├── transformation/         # Transform layer (staging, dimensions, facts, metrics)
│   ├── storage/                # DuckDB connection manager + DDL
│   ├── analytics/              # Query layer (workout, content, nutrition, cross-domain)
│   ├── visualization/          # Streamlit dashboard (4 pages)
│   └── pipeline/               # CLI runner + seed data generator
├── tests/                      # pytest suite
├── data/raw/                   # Raw API responses
├── Makefile                    # make setup / seed / pipeline / dashboard
└── requirements.txt
```

## Running Tests

```bash
make test
```

## Built By

Clement (@Clement_prb) — Data Engineering Portfolio Project
