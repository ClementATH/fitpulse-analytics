"""
FitPulse Analytics - Streamlit Dashboard
Main entry point.
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.storage.database import Database
from config.settings import DB_PATH

st.set_page_config(
    page_title="FitPulse Analytics",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_db():
    return Database()


def main():
    db = get_db()

    if not DB_PATH.exists():
        st.error("Database not found. Run `make seed && make pipeline` first.")
        return

    st.title("FitPulse Analytics")
    st.markdown("*Data-driven fitness intelligence — workouts, nutrition, content, all connected.*")

    # Overview metrics
    col1, col2, col3, col4 = st.columns(4)

    try:
        workout_sets = db.row_count("fact_workout_set")
        meal_entries = db.row_count("fact_meal_log")
        yt_metrics = db.row_count("fact_youtube_daily")
        body_days = db.row_count("fact_body_metrics")
    except Exception:
        st.warning("Run `make pipeline` to populate the database.")
        return

    col1.metric("Workout Sets", f"{workout_sets:,}")
    col2.metric("Meal Entries", f"{meal_entries:,}")
    col3.metric("YouTube Data Points", f"{yt_metrics:,}")
    col4.metric("Body Metric Days", f"{body_days:,}")

    st.divider()

    # Quick cross-domain chart
    st.subheader("Weekly Overview")
    try:
        from src.analytics.cross_domain import get_weekly_overview
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        df = get_weekly_overview(db)
        if not df.empty:
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=(
                    "Avg Daily Training Volume",
                    "Avg Daily Calories",
                    "Avg Daily YouTube Views",
                    "Avg Sleep Hours"
                ),
            )

            fig.add_trace(
                go.Bar(x=df["week_start"], y=df["avg_daily_volume"],
                       name="Volume", marker_color="#FF6B6B"),
                row=1, col=1
            )
            fig.add_trace(
                go.Bar(x=df["week_start"], y=df["avg_daily_calories"],
                       name="Calories", marker_color="#4ECDC4"),
                row=1, col=2
            )
            fig.add_trace(
                go.Bar(x=df["week_start"], y=df["avg_daily_views"],
                       name="Views", marker_color="#45B7D1"),
                row=2, col=1
            )
            fig.add_trace(
                go.Scatter(x=df["week_start"], y=df["avg_sleep"],
                           name="Sleep", mode="lines+markers",
                           line=dict(color="#96CEB4", width=2)),
                row=2, col=2
            )

            fig.update_layout(height=500, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.info(f"Run full pipeline to see overview charts: {e}")

    st.divider()
    st.markdown("""
    ### Navigate
    Use the sidebar to explore detailed dashboards:
    - **Workout Dashboard** — PRs, volume progression, exercise analysis
    - **Content Performance** — YouTube analytics by topic and video
    - **Nutrition Tracker** — Daily macros, meal distribution, protein tracking
    - **Cross Analysis** — Correlations between training, content, nutrition, and recovery
    """)

    st.caption("Built by Clement (@Clement_prb) | FitPulse Analytics v1.0")


if __name__ == "__main__":
    main()
