import json
from pathlib import Path

import pytest

from ingestion.wikimedia import CATALOGUE_FILE, load_articles
from ingestion.transform_wikimedia import load_catalogue_by_page_id


def test_load_articles_uses_all_enabled_catalogue_titles():
    articles = load_articles()

    assert len(articles) == 6
    assert [article["title"] for article in articles] == [
        "Dune: Part Three",
        "Avengers: Doomsday",
        "Grand Theft Auto VI",
        "The Batman: Part II",
        "Avatar: Fire and Ash",
        "Spider-Man: Beyond the Spider-Verse",
    ]
    assert len({article["page_id"] for article in articles}) == 6


def test_load_articles_rejects_duplicate_page_ids(tmp_path: Path):
    catalogue = json.loads(CATALOGUE_FILE.read_text(encoding="utf-8"))
    catalogue["titles"][1]["wikipedia_page_id"] = catalogue["titles"][0][
        "wikipedia_page_id"
    ]
    catalogue_file = tmp_path / "titles.json"
    catalogue_file.write_text(json.dumps(catalogue), encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate wikipedia_page_id"):
        load_articles(catalogue_file)


def test_transform_catalogue_lookup_contains_all_enabled_titles():
    catalogue_by_page_id = load_catalogue_by_page_id()

    assert len(catalogue_by_page_id) == 6
    assert catalogue_by_page_id[70042775]["slug"] == "gta-vi"
