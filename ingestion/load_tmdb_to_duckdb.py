
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent.parent
PARQUET = ROOT / "data" / "processed" / "tmdb_titles.parquet"
DATABASE = ROOT / "data" / "processed" / "pop_culture_pulse.duckdb"


def main():
    if not PARQUET.exists():
        raise FileNotFoundError(PARQUET)

    con = duckdb.connect(str(DATABASE))

    try:
        path = str(PARQUET).replace("\\", "/")

        con.execute(f"""
            CREATE OR REPLACE TABLE raw_tmdb_titles AS
            SELECT * FROM read_parquet('{path}')
        """)

        print(con.execute("""
            SELECT title, tmdb_id, release_date, popularity
            FROM raw_tmdb_titles
        """).df())

        print("\nTMDB data loaded into DuckDB!")

    finally:
        con.close()


if __name__ == "__main__":
    main()
