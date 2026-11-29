
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "config" / "titles.json"

with FILE.open(encoding="utf-8") as f:
    catalogue = json.load(f)["titles"]

enabled = [item for item in catalogue if item["enabled"]]

print(f"Total enabled titles: {len(enabled)}")
print(f"Movies: {sum(t['category'] == 'movie' for t in enabled)}")
print(f"Games: {sum(t['category'] == 'game' for t in enabled)}")

for title in enabled:
    print(
        f"{title['name']} | "
        f"{title['category']} | "
        f"Wikipedia ID: {title['wikipedia_page_id']} | "
        f"Metadata ID: {title['metadata_id']}"
    )
