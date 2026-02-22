"""
Content Performance Dashboard - YouTube analytics.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.storage.database import Database
from src.analytics.content_analytics import (
    get_content_overview,
    get_engagement_by_topic,
    get_daily_views_trend,
    get_top_performing_videos,
)

st.set_page_config(page_title="Content Performance", page_icon="📺", layout="wide")

st.title("Content Performance")
st.markdown("*YouTube channel analytics — views, engagement, and content strategy insights.*")


@st.cache_resource
def get_db():
    return Database()


db = get_db()

# Top-level metrics
overview = get_content_overview(db)
if not overview.empty:
    total_views = overview["total_views"].sum()
    total_likes = overview["total_likes"].sum()
    avg_engagement = overview["avg_engagement_rate"].mean()
    total_videos = len(overview)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Views", f"{total_views:,.0f}")
    col2.metric("Total Likes", f"{total_likes:,.0f}")
    col3.metric("Avg Engagement", f"{avg_engagement:.2%}")
    col4.metric("Videos Published", total_videos)

st.divider()

# Daily views trend
st.subheader("Daily Views Trend")
daily = get_daily_views_trend(db)
if not daily.empty:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily["full_date"], y=daily["total_views"],
        mode="lines", name="Daily Views",
        fill="tozeroy", fillcolor="rgba(69, 183, 209, 0.2)",
        line=dict(color="#45B7D1", width=1.5)
    ))
    fig.update_layout(height=300, margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)

# Engagement by topic
with col1:
    st.subheader("Engagement by Topic")
    by_topic = get_engagement_by_topic(db)
    if not by_topic.empty:
        fig = px.bar(by_topic, x="topic", y="avg_engagement_rate",
                     color="total_views", color_continuous_scale="Blues",
                     text=by_topic["avg_engagement_rate"].apply(lambda x: f"{x:.2%}"))
        fig.update_layout(height=350, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)

# Views by topic (pie)
with col2:
    st.subheader("Views by Topic")
    if not by_topic.empty:
        fig = px.pie(by_topic, values="total_views", names="topic",
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=350, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)

st.divider()

# Top performing videos
st.subheader("Top Performing Videos")
top_vids = get_top_performing_videos(db, limit=10)
if not top_vids.empty:
    fig = px.bar(top_vids, x="total_views", y="title", orientation="h",
                 color="topic", color_discrete_sequence=px.colors.qualitative.Set2,
                 text=top_vids["total_views"].apply(lambda x: f"{x:,.0f}"))
    fig.update_layout(height=400, margin=dict(t=20), yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig, use_container_width=True)

# Full table
st.subheader("All Videos")
if not overview.empty:
    st.dataframe(overview, use_container_width=True, hide_index=True)
