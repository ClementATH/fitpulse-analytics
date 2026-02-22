"""
Workout Dashboard - PRs, volume progression, exercise analysis.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.storage.database import Database
from src.analytics.workout_analytics import (
    get_personal_records,
    get_volume_progression,
    get_workout_frequency,
    get_exercise_summary,
    get_pr_timeline,
)

st.set_page_config(page_title="Workout Dashboard", page_icon="🏋️", layout="wide")

st.title("Workout Dashboard")
st.markdown("*Track your strength progression and training patterns.*")


@st.cache_resource
def get_db():
    return Database()


db = get_db()

# Personal Records
st.subheader("Personal Records")
prs = get_personal_records(db)
if not prs.empty:
    # Show top PRs as metrics
    top_exercises = prs.head(5)
    cols = st.columns(len(top_exercises))
    for i, (_, row) in enumerate(top_exercises.iterrows()):
        cols[i].metric(
            row["exercise_name"],
            f"{row['max_weight']:.0f} lbs",
            f"Est 1RM: {row['estimated_1rm']:.0f}"
        )

st.divider()

# Exercise selector for detailed analysis
exercises = get_exercise_summary(db)
if not exercises.empty:
    exercise_list = exercises["exercise_name"].tolist()
    selected_exercise = st.selectbox("Select exercise for detailed analysis", exercise_list)

    col1, col2 = st.columns(2)

    # Volume progression
    with col1:
        st.subheader("Volume Progression")
        vol = get_volume_progression(db, selected_exercise)
        if not vol.empty:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=vol["full_date"], y=vol["daily_volume"],
                name="Daily Volume", marker_color="#FF6B6B", opacity=0.6
            ))
            fig.add_trace(go.Scatter(
                x=vol["full_date"], y=vol["rolling_7d_volume"],
                name="7-Day Rolling", mode="lines",
                line=dict(color="#E63946", width=2)
            ))
            fig.update_layout(height=350, margin=dict(t=20))
            st.plotly_chart(fig, use_container_width=True)

    # PR timeline
    with col2:
        st.subheader("PR Timeline")
        pr_data = get_pr_timeline(db, selected_exercise)
        if not pr_data.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=pr_data["full_date"], y=pr_data["estimated_1rm"],
                mode="markers", name="Estimated 1RM",
                marker=dict(size=6, color="#45B7D1", opacity=0.5)
            ))
            fig.add_trace(go.Scatter(
                x=pr_data["full_date"], y=pr_data["running_pr"],
                mode="lines", name="Running PR",
                line=dict(color="#E63946", width=2)
            ))
            fig.update_layout(height=350, margin=dict(t=20))
            st.plotly_chart(fig, use_container_width=True)

st.divider()

# Workout frequency by day of week
col1, col2 = st.columns(2)

with col1:
    st.subheader("Training Frequency by Day")
    freq = get_workout_frequency(db)
    if not freq.empty:
        fig = px.bar(freq, x="day_name", y="workout_days",
                     color="total_volume", color_continuous_scale="Reds")
        fig.update_layout(height=300, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Exercise Volume Breakdown")
    if not exercises.empty:
        top10 = exercises.head(10)
        fig = px.bar(top10, x="total_volume", y="exercise_name",
                     orientation="h", color="category",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=300, margin=dict(t=20), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)

# Exercise details table
st.subheader("Exercise Summary")
if not exercises.empty:
    display_cols = ["exercise_name", "category", "primary_muscles",
                    "total_sets", "training_days", "total_volume",
                    "max_weight", "best_estimated_1rm"]
    available = [c for c in display_cols if c in exercises.columns]
    st.dataframe(exercises[available].head(15), use_container_width=True, hide_index=True)
