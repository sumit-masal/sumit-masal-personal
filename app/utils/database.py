
import json
from pathlib import Path

import duckdb
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "pop_culture_pulse.duckdb"
)
CATALOGUE_PATH = PROJECT_ROOT / "config" / "titles.json"
GDELT_FILE = PROJECT_ROOT / "data" / "processed" / "gdelt_articles.parquet"


@st.cache_resource
def get_connection():
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_PATH}"
        )

    return duckdb.connect(str(DATABASE_PATH), read_only=True)


@st.cache_data(ttl=300)
def get_daily_interest():
    con = get_connection()

    return con.execute("""
        SELECT
            article_title,
            pageview_date,
            daily_views,
            rolling_7_day_avg,
            cumulative_views,
            daily_rank
        FROM main.mart_daily_interest
        ORDER BY pageview_date
    """).df()


@st.cache_data(ttl=300)
def get_movie_metadata():
    con = get_connection()

    return con.execute("""
        SELECT
            title,
            tmdb_id,
            overview,
            release_date,
            poster_path,
            backdrop_path,
            popularity,
            vote_average,
            vote_count
        FROM main.raw_tmdb_titles
    """).df()


@st.cache_data
def get_tracked_titles():
    """Return enabled catalogue entries for UI fallbacks and labels."""

    with CATALOGUE_PATH.open("r", encoding="utf-8") as file:
        titles = json.load(file).get("titles", [])

    return [
        {
            "title": title["wikipedia_title"],
            "category": title["category"],
            "metadata_provider": title["metadata_provider"],
            "image_url": title.get("image_url"),
        }
        for title in titles
        if title.get("enabled") and title.get("wikipedia_title")
    ]


@st.cache_data(ttl=300)
def get_news_articles():
    """Load optional GDELT coverage without making the app depend on it."""

    if not GDELT_FILE.exists():
        return None

    return duckdb.sql(
        f"SELECT * FROM read_parquet('{str(GDELT_FILE).replace(chr(92), '/')}')"
    ).df()
