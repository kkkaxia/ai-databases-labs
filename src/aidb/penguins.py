"""Reads the Palmer Penguins file. Every tool gets its data from here, so all of them start from the same rows."""

from __future__ import annotations

import csv
from pathlib import Path

FILE = Path(__file__).parents[2] / "data" / "penguins.csv"
TYPES = {
    "species": str,
    "island": str,
    "bill_length_mm": float,
    "bill_depth_mm": float,
    "flipper_length_mm": int,
    "body_mass_g": int,
    "sex": str,
    "year": int,
}
MEASUREMENTS = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]

Row = dict[str, str | int | float | None]


def read(path: Path = FILE) -> list[Row]:
    """Rows with their types, a missing value (NA or an empty field) as None, and a number of the row as id."""
    with path.open(newline="", encoding="utf-8") as file:
        return [{"id": number} | _typed(row) for number, row in enumerate(csv.DictReader(file), 1)]


def _typed(row: dict[str, str]) -> Row:
    return {name: None if row[name] in ("", "NA") else kind(row[name]) for name, kind in TYPES.items()}
