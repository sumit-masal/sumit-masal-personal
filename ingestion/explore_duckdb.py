
from pathlib import Path

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent

PARQUET_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "wikimedia_pageviews.parquet"
)

con = duckdb.connect(database=":memory:")

parquet_path = str(PARQUET_FILE).replace("\\", "/")


def run_query(title: str, query: str):
    print(f"\n{title}")
    print("=" * 70)
    print(con.execute(query).df().to_string(index=False))


# 1. Inspect the dataset
run_query(
    "DATASET SCHEMA",
    f"""
    DESCRIBE
    SELECT *
    FROM read_parquet('{parquet_path}')
    """
)

# 2. Total views per article
run_query(
    "TOTAL PAGEVIEWS PER ARTICLE",
    f"""
    SELECT
        article_title,
        COUNT(*) AS total_days,
        SUM(views) AS total_views,
        ROUND(AVG(views), 2) AS average_daily_views
    FROM read_parquet('{parquet_path}')
    GROUP BY article_title
    ORDER BY total_views DESC
    """
)

# 3. Daily comparison
run_query(
    "DAILY PAGEVIEW COMPARISON",
    f"""
    SELECT
        pageview_date,
        article_title,
        views
    FROM read_parquet('{parquet_path}')
    ORDER BY pageview_date, article_title
    """
)

# 4. Top five attention days per article
run_query(
    "TOP FIVE PAGEVIEW DAYS",
    f"""
    SELECT *
    FROM (
        SELECT
            article_title,
            pageview_date,
            views,
            ROW_NUMBER() OVER (
                PARTITION BY article_title
                ORDER BY views DESC
            ) AS ranking
        FROM read_parquet('{parquet_path}')
    )
    WHERE ranking <= 5
    ORDER BY article_title, ranking
    """
)

con.close()
