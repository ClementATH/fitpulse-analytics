"""
YouTube content analytics queries.
"""

import pandas as pd
from src.storage.database import Database


def get_content_overview(db: Database) -> pd.DataFrame:
    """Get performance overview of all videos."""
    return db.query_df("""
        SELECT * FROM v_content_performance
        ORDER BY total_views DESC
    """)


def get_engagement_by_topic(db: Database) -> pd.DataFrame:
    """Get average engagement rate by content topic."""
    return db.query_df("""
        SELECT
            v.topic,
            COUNT(DISTINCT v.video_key) AS video_count,
            SUM(f.views) AS total_views,
            SUM(f.likes) AS total_likes,
            AVG(f.engagement_rate) AS avg_engagement_rate
        FROM fact_youtube_daily f
        JOIN dim_youtube_video v ON f.video_key = v.video_key
        GROUP BY v.topic
        ORDER BY avg_engagement_rate DESC
    """)


def get_daily_views_trend(db: Database) -> pd.DataFrame:
    """Get total daily views across all videos."""
    return db.query_df("""
        SELECT
            dd.full_date,
            SUM(f.views) AS total_views,
            SUM(f.likes) AS total_likes,
            SUM(f.comments) AS total_comments,
            AVG(f.engagement_rate) AS avg_engagement
        FROM fact_youtube_daily f
        JOIN dim_date dd ON f.date_key = dd.date_key
        GROUP BY dd.full_date
        ORDER BY dd.full_date
    """)


def get_top_performing_videos(db: Database, limit: int = 10) -> pd.DataFrame:
    """Get top performing videos by total views."""
    return db.query_df(f"""
        SELECT
            v.title,
            v.topic,
            v.published_at,
            SUM(f.views) AS total_views,
            SUM(f.likes) AS total_likes,
            AVG(f.engagement_rate) AS avg_engagement
        FROM fact_youtube_daily f
        JOIN dim_youtube_video v ON f.video_key = v.video_key
        GROUP BY v.title, v.topic, v.published_at
        ORDER BY total_views DESC
        LIMIT {limit}
    """)
