"""Data preparation and validation shared by the dashboard and tests."""

import csv
import math
from pathlib import Path

COLUMNS = ("animal_id", "name", "animal_type", "breed", "outcome_type",
           "location_lat", "location_long")
SAMPLE_FILE = Path(__file__).parent / "data" / "sample_outcomes.csv"


def load_sample_data(path=SAMPLE_FILE):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def normalize_records(records):
    """Keep only documented display fields; omit MongoDB-specific ObjectIds."""
    return [{field: record.get(field, "") for field in COLUMNS} for record in records]


def filter_animals(records, animal_type):
    if animal_type == "All":
        return list(records)
    return [record for record in records if record.get("animal_type") == animal_type]


def selected_location(records, selected_rows):
    """Return (latitude, longitude) for a valid selected row, otherwise None."""
    if not records:
        return None
    row = selected_rows[0] if selected_rows else 0
    if not isinstance(row, int) or row < 0 or row >= len(records):
        return None
    try:
        lat = float(records[row]["location_lat"])
        lon = float(records[row]["location_long"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (math.isfinite(lat) and math.isfinite(lon)):
        return None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    return lat, lon
