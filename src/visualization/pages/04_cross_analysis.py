"""
Cross-Domain Analysis Dashboard - Correlations between training, content, nutrition, recovery.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.storage.database import Database
from src.analytics.cross_domain import (
    get_training_vs_content,
    get_workout_content_correlation,
    get_nutrition_performance_link,
    get_sleep_performance_link,
    get_weekly_overview,
)

st.set_page_config(page_title="Cross Analysis", page_icon="🔗", layout="wide")

st.title("Cross-Domain Analysis")
st.markdown("*The headline question: How do training, nutrition, content, and recovery interact?*")


@st.cache_resource
def get_db():
    return Database()


db = get_db()

# Weekly overview with all domains
st.subheader("Weekly Cross-Domain Overview")
weekly = get_weekly_overview(db)
if not weekly.empty:
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Training Volume vs YouTube Views",
            "Calories vs Protein",
            "Sleep vs Training Volume",
            "Weight Trend"
        ),
    )

    fig.add_trace(
        go.Bar(x=weekly["week_start"], y=weekly["avg_daily_volume"],
               name="Volume", marker_color="#FF6B6B"),
        row=1, col=1
    )
    fig.add_trace(
        go.Scatter(x=weekly["week_start"], y=weekly["avg_daily_views"],
                   name="Views", mode="lines+markers",
                   line=dict(color="#45B7D1", width=2), yaxis="y2"),
        row=1, col=1
    )

    fig.add_trace(
        go.Bar(x=weekly["week_start"], y=weekly["avg_daily_calories"],
               name="Calories", marker_color="#4ECDC4"),
        row=1, col=2
    )
    fig.add_trace(
        go.Scatter(x=weekly["week_start"], y=weekly["avg_daily_protein"],
                   name="Protein", mode="lines+markers",
                   line=dict(color="#E63946", width=2)),
        row=1, col=2
    )

    fig.add_trace(
        go.Scatter(x=weekly["week_start"], y=weekly["avg_sleep"],
                   name="Sleep", mode="lines+markers",
                   line=dict(color="#96CEB4", width=2)),
        row=2, col=1
    )

    fig.add_trace(
        go.Scatter(x=weekly["week_start"], y=weekly["avg_weight"],
                   name="Weight (kg)", mode="lines+markers",
                   line=dict(color="#FFEAA7", width=2)),
        row=2, col=2
    )

    fig.update_layout(height=500, showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Correlation insights
st.subheader("Key Insights")

col1, col2, col3 = st.columns(3)

# Content posting vs training
with col1:
    st.markdown("**Does posting content affect training?**")
    corr = get_workout_content_correlation(db)
    if not corr.empty:
        fig = px.bar(corr, x="posted_content", y="avg_training_volume",
                     color="posted_content",
                     color_discrete_sequence=["#45B7D1", "#FF6B6B"],
                     text=corr["avg_training_volume"].apply(lambda x: f"{x:,.0f}"))
        fig.update_layout(height=300, margin=dict(t=20), showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Based on {corr['days'].sum()} training days")

# Protein vs performance
with col2:
    st.markdown("**Protein intake → Training volume?**")
    prot = get_nutrition_performance_link(db)
    if not prot.empty:
        fig = px.bar(prot, x="protein_bucket", y="avg_training_volume",
                     color="avg_protein",
                     color_continuous_scale="Reds",
                     text=prot["avg_training_volume"].apply(lambda x: f"{x:,.0f}"))
        fig.update_layout(height=300, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Across {prot['days'].sum()} days with both data")

# Sleep vs performance
with col3:
    st.markdown("**Sleep → Training volume?**")
    sleep = get_sleep_performance_link(db)
    if not sleep.empty:
        fig = px.bar(sleep, x="sleep_bucket", y="avg_training_volume",
                     color="avg_sleep",
                     color_continuous_scale="Greens",
                     text=sleep["avg_training_volume"].apply(lambda x: f"{x:,.0f}"))
        fig.update_layout(height=300, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Across {sleep['days'].sum()} days with both data")

st.divider()

# Daily cross-domain data table
st.subheader("Daily Cross-Domain Data")
daily = get_training_vs_content(db)
if not daily.empty:
    # Scatter: training volume vs calories
    fig = px.scatter(
        daily[daily["training_volume"] > 0],
        x="calories_consumed", y="training_volume",
        color="sleep_hours", size="youtube_views",
        color_continuous_scale="Viridis",
        hover_data=["full_date", "protein_consumed"],
        labels={
            "calories_consumed": "Daily Calories",
            "training_volume": "Training Volume (lbs)",
            "sleep_hours": "Sleep (hrs)",
            "youtube_views": "YT Views",
        },
    )
    fig.update_layout(height=400, margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(daily.tail(14), use_container_width=True, hide_index=True)
