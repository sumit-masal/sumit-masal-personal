import json
from datetime import date
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PREDICTIONS_FILE = PROJECT_ROOT / "data" / "app" / "hype_predictions.json"


def load_predictions() -> list[dict]:
    """Load locally stored community predictions."""

    if not PREDICTIONS_FILE.exists():
        return []

    with PREDICTIONS_FILE.open("r", encoding="utf-8") as file:
        predictions = json.load(file)

    return predictions if isinstance(predictions, list) else []


def save_prediction(name: str, title: str, prediction: str, prediction_date: date):
    """Append one user prediction to the local project record."""

    predictions = load_predictions()
    predictions.append(
        {
            "name": name.strip(),
            "title": title,
            "prediction": prediction,
            "prediction_date": prediction_date.isoformat(),
        }
    )
    PREDICTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with PREDICTIONS_FILE.open("w", encoding="utf-8") as file:
        json.dump(predictions, file, indent=2, ensure_ascii=False)


def resolve_prediction(prediction: dict, daily: pd.DataFrame) -> tuple[str, str]:
    """Evaluate a prediction after a later pageview observation exists."""

    if prediction.get("demo_outcome"):
        return prediction["demo_outcome"], prediction.get(
            "outcome_summary", "Demo result."
        )

    prediction_date = pd.to_datetime(prediction["prediction_date"]).date()
    title_data = daily[daily["article_title"] == prediction["title"]].sort_values(
        "pageview_date"
    )
    before = title_data[title_data["pageview_date"].dt.date <= prediction_date]
    after = title_data[title_data["pageview_date"].dt.date > prediction_date]

    if before.empty or after.empty:
        return "Pending", "Waiting for the next observed pageview day."

    starting_views = float(before.iloc[-1]["daily_views"])
    next_views = float(after.iloc[0]["daily_views"])
    change = (next_views - starting_views) / max(starting_views, 1)

    if change > 0.05:
        actual = "Rises next week"
    elif change < -0.05:
        actual = "Falls next week"
    else:
        actual = "Stays steady"

    status = "Succeeded" if prediction["prediction"] == actual else "Missed"
    return status, f"Next observation: {actual.lower()} ({change:+.1%})."
