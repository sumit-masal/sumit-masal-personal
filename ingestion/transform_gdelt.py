
import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "gdelt"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = PROCESSED_DIR / "gdelt_articles.parquet"


def load_raw_articles():
    records = []

    for filepath in RAW_DIR.glob("*.json"):
        with filepath.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        title_name = payload.get("title")
        ingested_at = payload.get("ingested_at")

        for article in payload.get("articles", []):
            records.append({
                "tracked_title": title_name,
                "article_title": article.get("title"),
                "url": article.get("url"),
                "domain": article.get("domain"),
                "published_at": article.get("seendate"),
                "language": article.get("language"),
                "source_country": article.get("sourcecountry"),
                "social_image": article.get("socialimage"),
                "ingested_at": ingested_at,
            })

    return records


def main():
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"GDELT raw directory not found: {RAW_DIR}")

    records = load_raw_articles()

    if not records:
        raise ValueError("No GDELT articles found in raw JSON files.")

    df = pd.DataFrame(records)

    # Parse GDELT timestamps such as 20261129T143000Z.
    df["published_at"] = pd.to_datetime(
        df["published_at"],
        format="%Y%m%dT%H%M%SZ",
        errors="coerce",
        utc=True,
    )

    df["ingested_at"] = pd.to_datetime(
        df["ingested_at"],
        errors="coerce",
        utc=True,
    )

    # Remove records without a usable article URL.
    df = df.dropna(subset=["url"])

    # Keep the latest ingested copy of each article per tracked title.
    df = df.sort_values("ingested_at")
    df = df.drop_duplicates(
        subset=["tracked_title", "url"],
        keep="last",
    )

    df = df.sort_values(
        ["tracked_title", "published_at"],
        ascending=[True, False],
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df.to_parquet(OUTPUT_FILE, index=False)

    print("GDELT transformation completed!")
    print(f"Articles processed: {len(df)}")
    print(f"Titles covered: {df['tracked_title'].nunique()}")
    print(f"Unique domains: {df['domain'].nunique()}")
    print(f"Output: {OUTPUT_FILE}")

    print("\nArticles per title:")
    print(
        df.groupby("tracked_title")
        .size()
        .to_string()
    )

    print("\nTop 10 news domains:")
    print(
        df["domain"]
        .value_counts()
        .head(10)
        .to_string()
    )


if __name__ == "__main__":
    main()
