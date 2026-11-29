
from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PARQUET_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "wikimedia_pageviews.parquet"
)

DATABASE_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "pop_culture_pulse.duckdb"
)


def main():
    if not PARQUET_FILE.exists():
        raise FileNotFoundError(
            f"Parquet file not found: {PARQUET_FILE}"
        )

    con = duckdb.connect(str(DATABASE_FILE))

    try:
        parquet_path = str(PARQUET_FILE).replace("\\", "/")

        con.execute(
            f"""
            CREATE OR REPLACE TABLE raw_wikimedia_pageviews AS
            SELECT *
            FROM read_parquet('{parquet_path}')
            """
        )

        result = con.execute(
            """
            SELECT
                COUNT(*) AS total_records,
                COUNT(DISTINCT page_id) AS total_articles,
                MIN(pageview_date) AS first_date,
                MAX(pageview_date) AS last_date,
                SUM(views) AS total_views
            FROM raw_wikimedia_pageviews
            """
        ).fetchone()

        print("Wikimedia data loaded successfully!")
        print(f"Database: {DATABASE_FILE}")
        print(f"Total records: {result[0]}")
        print(f"Total articles: {result[1]}")
        print(f"Date range: {result[2]} to {result[3]}")
        print(f"Total views: {result[4]:,}")

    finally:
        con.close()


if __name__ == "__main__":
    main()
