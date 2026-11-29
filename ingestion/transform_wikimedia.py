
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field


PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "wikimedia"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CATALOGUE_FILE = PROJECT_ROOT / "config" / "titles.json"

OUTPUT_FILE = PROCESSED_DIR / "wikimedia_pageviews.parquet"


def load_catalogue_by_page_id() -> dict[int, dict]:
    """Return enabled catalogue records keyed by Wikimedia page ID."""

    with CATALOGUE_FILE.open("r", encoding="utf-8") as file:
        titles = json.load(file).get("titles", [])

    return {
        title["wikipedia_page_id"]: title
        for title in titles
        if title.get("enabled") and title.get("wikipedia_page_id")
    }


class PageviewRecord(BaseModel):
    """Validated representation of one daily pageview record."""

    model_config = ConfigDict(extra="forbid")

    project: str
    article: str
    granularity: str
    timestamp: str
    access: str
    agent: str
    views: int = Field(ge=0)


def transform_raw_file(
    file_path: Path,
    catalogue_by_page_id: dict[int, dict],
) -> list[dict]:
    """Read one raw response and convert it into validated records."""

    with file_path.open("r", encoding="utf-8") as file:
        raw_data = json.load(file)

    metadata = raw_data["metadata"]
    items = raw_data["response"].get("items", [])
    catalogue_title = catalogue_by_page_id.get(metadata["page_id"], {})

    records = []

    for item in items:
        validated = PageviewRecord.model_validate(item)

        # Convert Wikimedia timestamp into a calendar date.
        pageview_date = datetime.strptime(
            validated.timestamp[:8],
            "%Y%m%d",
        ).date()

        record = {
            "page_id": metadata["page_id"],
            "title_slug": metadata.get("title_slug", catalogue_title.get("slug")),
            "title_name": metadata.get("title_name", catalogue_title.get("name")),
            "category": metadata.get("category", catalogue_title.get("category")),
            "article_title": metadata["article_title"],
            "pageview_date": pageview_date,
            "views": validated.views,
            "project": validated.project,
            "access": validated.access,
            "agent": validated.agent,
            "granularity": validated.granularity,
            "ingested_at": metadata["ingested_at"],
        }

        records.append(record)

    return records


def main():
    """Transform all raw Wikimedia files into Parquet."""

    print("WIKIMEDIA DATA TRANSFORMATION")
    print("=" * 50)

    raw_files = sorted(RAW_DIR.glob("*.json"))

    if not raw_files:
        raise FileNotFoundError(
            f"No raw JSON files found in {RAW_DIR}"
        )

    all_records = []
    catalogue_by_page_id = load_catalogue_by_page_id()

    for file_path in raw_files:
        print(f"Processing: {file_path.name}")

        records = transform_raw_file(file_path, catalogue_by_page_id)
        all_records.extend(records)

        print(f"Validated records: {len(records)}")

    dataframe = pd.DataFrame(all_records)

    # Keep the latest ingested version of each logical record.
    dataframe = dataframe.sort_values("ingested_at")

    dataframe = dataframe.drop_duplicates(
        subset=[
            "page_id",
            "pageview_date",
            "access",
            "agent",
            "granularity",
        ],
        keep="last",
    )

    dataframe = dataframe.sort_values(
        ["page_id", "pageview_date"]
    ).reset_index(drop=True)

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataframe.to_parquet(
        OUTPUT_FILE,
        index=False,
        engine="pyarrow",
    )

    print("\nTRANSFORMATION SUMMARY")
    print("-" * 50)
    print(f"Raw files processed: {len(raw_files)}")
    print(f"Total raw records: {len(all_records)}")
    print(f"Unique processed records: {len(dataframe)}")
    print(f"Articles: {dataframe['article_title'].nunique()}")
    print(f"Output: {OUTPUT_FILE.relative_to(PROJECT_ROOT)}")

    print("\nRecords per article:")

    print(
        dataframe.groupby("article_title")["views"]
        .agg(["count", "sum"])
        .to_string()
    )

    print("\nTransformation completed successfully.")


if __name__ == "__main__":
    main()
