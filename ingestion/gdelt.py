
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw" / "gdelt"
CATALOGUE_FILE = PROJECT_ROOT / "config" / "titles.json"

API_URL = "https://api.gdeltproject.org/api/v2/doc/doc"


def load_titles(catalogue_file: Path = CATALOGUE_FILE) -> list[dict]:
    """Build quoted GDELT searches from enabled catalogue titles."""

    with catalogue_file.open("r", encoding="utf-8") as file:
        titles = json.load(file).get("titles", [])

    tracked_titles = [
        {
            "title": title["wikipedia_title"],
            "query": f'"{title["wikipedia_title"]}"',
        }
        for title in titles
        if title.get("enabled") and title.get("wikipedia_title")
    ]

    if not tracked_titles:
        raise ValueError("Catalogue contains no enabled GDELT titles.")

    return tracked_titles

HEADERS = {
    "User-Agent": "PopCulturePulse/1.0 (research project)"
}


def fetch_articles(title, query):
    params = {
        "query": query,
        "mode": "ArtList",
        "format": "json",
        "timespan": "3m",
        "maxrecords": 100,
        "sort": "DateDesc",
    }

    for attempt in range(3):
        try:
            response = requests.get(
                API_URL,
                params=params,
                headers=HEADERS,
                timeout=45,
            )

            if response.status_code == 429:
                wait = 10 * (attempt + 1)
                print(f"Rate limited. Waiting {wait}s...")
                time.sleep(wait)
                continue

            response.raise_for_status()
            payload = response.json()

            articles = payload.get("articles", [])

            if not isinstance(articles, list):
                raise ValueError("Unexpected GDELT response structure")

            return payload

        except (requests.RequestException, ValueError) as error:
            if attempt == 2:
                raise RuntimeError(
                    f"GDELT request failed for {title}: {error}"
                ) from error

            time.sleep(5 * (attempt + 1))

    return {"articles": []}


def save_raw_response(title, payload):
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    safe_title = title.lower().replace(":", "").replace(" ", "_")
    timestamp = datetime.now(timezone.utc)

    filename = (
        f"{safe_title}_{timestamp.strftime('%Y%m%dT%H%M%SZ')}.json"
    )

    output = {
        "source": "GDELT DOC 2.0",
        "title": title,
        "ingested_at": timestamp.isoformat(),
        "articles": payload.get("articles", []),
    }

    filepath = RAW_DIR / filename

    with filepath.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    return filepath


def main():
    titles = load_titles()
    print(f"GDELT catalogue titles: {len(titles)}")

    for index, item in enumerate(titles):
        title = item["title"]

        print(f"\nFetching news: {title}")

        payload = fetch_articles(title, item["query"])
        articles = payload.get("articles", [])

        filepath = save_raw_response(title, payload)

        print(f"Articles received: {len(articles)}")
        print(f"Saved: {filepath}")

        # GDELT asks users to limit requests to one every 5 seconds.
        if index < len(titles) - 1:
            time.sleep(6)

    print("\nGDELT ingestion completed!")


if __name__ == "__main__":
    main()
