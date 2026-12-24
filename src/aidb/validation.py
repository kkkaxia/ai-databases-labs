"""A schema for the penguin table, and errors planted on purpose to see which ones it finds."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd
import pandera.pandas as pa

from aidb.penguins import MEASUREMENTS, Row

COMPLETE = "measurements complete"

SCHEMA = pa.DataFrameSchema(
    {
        "id": pa.Column(int, unique=True, report_duplicates="exclude_first"),
        "species": pa.Column(str, pa.Check.isin(["Adelie", "Chinstrap", "Gentoo"])),
        "island": pa.Column(str, pa.Check.isin(["Biscoe", "Dream", "Torgersen"])),
        "bill_length_mm": pa.Column(float, pa.Check.in_range(25, 70), nullable=True),
        "bill_depth_mm": pa.Column(float, pa.Check.in_range(10, 25), nullable=True),
        "flipper_length_mm": pa.Column(float, pa.Check.in_range(150, 250), nullable=True),
        "body_mass_g": pa.Column(float, pa.Check.in_range(2000, 7000), nullable=True),
        "sex": pa.Column(str, pa.Check.isin(["female", "male"]), nullable=True),
        "year": pa.Column(int, pa.Check.isin([2007, 2008, 2009])),
    },
    # a penguin was either measured completely or not at all
    checks=pa.Check(lambda df: df[MEASUREMENTS].isna().sum(axis=1).isin([0, len(MEASUREMENTS)]), name=COMPLETE),
)


@dataclass(frozen=True)
class Planted:
    row: int
    kind: str


@dataclass(frozen=True)
class Kind:
    place: str  # the column or the check that should report the error
    spoil: Callable[[Row], Row]


KINDS = {
    "species in lower case": Kind("species", lambda r: r | {"species": r["species"].lower()}),
    "species missing": Kind("species", lambda r: r | {"species": None}),
    "island misspelt": Kind("island", lambda r: r | {"island": r["island"] + "n"}),
    "bill length and depth swapped": Kind(
        "bill_length_mm", lambda r: r | {"bill_length_mm": r["bill_depth_mm"], "bill_depth_mm": r["bill_length_mm"]}
    ),
    "flipper in centimetres": Kind(
        "flipper_length_mm", lambda r: r | {"flipper_length_mm": r["flipper_length_mm"] / 10}
    ),
    "mass in kilograms": Kind("body_mass_g", lambda r: r | {"body_mass_g": r["body_mass_g"] / 1000}),
    "mass below zero": Kind("body_mass_g", lambda r: r | {"body_mass_g": -r["body_mass_g"]}),
    "sex not male or female": Kind("sex", lambda r: r | {"sex": "."}),
    "year 2070": Kind("year", lambda r: r | {"year": 2070}),
    "one measurement lost": Kind(COMPLETE, lambda r: r | {"bill_depth_mm": None}),
    "row repeated": Kind("id", lambda r: r),
    "mass 500 g too high": Kind("body_mass_g", lambda r: r | {"body_mass_g": r["body_mass_g"] + 500}),
}


def plant(rows: list[Row], each: int, rng: np.random.Generator) -> tuple[pd.DataFrame, list[Planted]]:
    """Spoil `each` random rows with every kind of error, one error per row. Returns the table and the errors."""
    table, planted = [dict(row) for row in rows], []
    complete = [i for i, row in enumerate(rows) if row["body_mass_g"] is not None]
    chosen = iter(rng.choice(complete, size=each * len(KINDS), replace=False).tolist())
    for name, kind in KINDS.items():
        for _ in range(each):
            row = next(chosen)
            if name == "row repeated":
                table.append(dict(table[row]))
                row = len(table) - 1
            else:
                table[row] = kind.spoil(table[row])
            planted.append(Planted(row, name))
    return frame(table), planted


def frame(rows: list[Row]) -> pd.DataFrame:
    return pd.DataFrame(rows).astype(dict.fromkeys(MEASUREMENTS, float))


def errors(df: pd.DataFrame) -> dict[int, set[str]]:
    """Row numbers with the columns or checks that reported them. An empty result means that the table is valid."""
    found = defaultdict(set)
    try:
        SCHEMA.validate(df, lazy=True)
    except pa.errors.SchemaErrors as problem:
        for case in problem.failure_cases.itertuples():
            found[int(case.index)].add(COMPLETE if case.check == COMPLETE else case.column)
    return dict(found)
