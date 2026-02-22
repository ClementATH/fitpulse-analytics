"""
Nutrition Tracker Dashboard - Daily macros, meal analysis.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from src.storage.database import Database
from src.analytics.nutrition_analytics import (
    get_daily_macros,
    get_macro_averages,
    get_meal_distribution,
    get_top_protein_foods,
    get_protein_per_kg,
)

st.set_page_config(page_title="Nutrition Tracker", page_icon="🥗", layout="wide")

st.title("Nutrition Tracker")
st.markdown("*Daily macro tracking, meal distribution, and protein analysis.*")


@st.cache_resource
def get_db():
    return Database()


db = get_db()

# Average macros
avgs = get_macro_averages(db)
if not avgs.empty:
    row = avgs.iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg Daily Calories", f"{row['avg_calories']:,.0f}")
    col2.metric("Avg Protein", f"{row['avg_protein']:.0f}g")
    col3.metric("Avg Carbs", f"{row['avg_carbs']:.0f}g")
    col4.metric("Avg Fat", f"{row['avg_fat']:.0f}g")

st.divider()

# Daily calorie and macro trend
st.subheader("Daily Nutrition Trend")
daily = get_daily_macros(db)
if not daily.empty:
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(x=daily["full_date"], y=daily["total_calories"],
               name="Calories", marker_color="rgba(78, 205, 196, 0.6)"),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(x=daily["full_date"], y=daily["total_protein"],
                   name="Protein (g)", mode="lines",
                   line=dict(color="#E63946", width=2)),
        secondary_y=True,
    )

    fig.update_yaxes(title_text="Calories", secondary_y=False)
    fig.update_yaxes(title_text="Protein (g)", secondary_y=True)
    fig.update_layout(height=350, margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)

col1, col2 = st.columns(2)

# Meal distribution
with col1:
    st.subheader("Calories by Meal Type")
    dist = get_meal_distribution(db)
    if not dist.empty:
        fig = px.pie(dist, values="total_calories", names="meal_type",
                     color_discrete_sequence=["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4"])
        fig.update_layout(height=350, margin=dict(t=20))
        st.plotly_chart(fig, use_container_width=True)

# Top protein foods
with col2:
    st.subheader("Top Protein Foods")
    top_protein = get_top_protein_foods(db, limit=8)
    if not top_protein.empty:
        fig = px.bar(top_protein, x="avg_protein_per_serving", y="food_name",
                     orientation="h", color="times_eaten",
                     color_continuous_scale="Greens",
                     text=top_protein["avg_protein_per_serving"].apply(lambda x: f"{x:.0f}g"))
        fig.update_layout(height=350, margin=dict(t=20), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)

st.divider()

# Protein per kg body weight
st.subheader("Protein Intake vs Body Weight")
ppkg = get_protein_per_kg(db)
if not ppkg.empty:
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=ppkg["full_date"], y=ppkg["protein_per_kg"],
        mode="lines+markers", name="Protein/kg",
        line=dict(color="#E63946", width=1.5),
        marker=dict(size=4)
    ))
    fig.add_hline(y=1.6, line_dash="dash", line_color="gray",
                  annotation_text="Target: 1.6g/kg")
    fig.update_yaxes(title_text="g protein / kg body weight")
    fig.update_layout(height=300, margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)

# Macro breakdown table
st.subheader("Daily Log")
if not daily.empty:
    st.dataframe(daily.tail(14), use_container_width=True, hide_index=True)
