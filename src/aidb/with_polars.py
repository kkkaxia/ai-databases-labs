"""The questions in polars."""

from __future__ import annotations

import polars as pl

from aidb.penguins import TYPES, Row
from aidb.questions import QUESTIONS, Answer

SCHEMA = {"id": pl.Int64} | {name: {str: pl.String, int: pl.Int64, float: pl.Float64}[t] for name, t in TYPES.items()}


def load(rows: list[Row]) -> pl.DataFrame:
    return pl.DataFrame(rows, schema=SCHEMA)


def answers(df: pl.DataFrame) -> dict[str, Answer]:
    return {name: ANSWERS[name](df).select(QUESTIONS[name].columns).rows() for name in QUESTIONS}


def heavy_chinstraps(df: pl.DataFrame) -> pl.DataFrame:
    mass = pl.col("body_mass_g")
    return (
        df.filter(pl.col("species") == "Chinstrap", pl.col("island") == "Dream", mass > 3500)
        .group_by("species")
        .agg(count=pl.len(), lightest=mass.min(), heaviest=mass.max())
    )


def longest_bills(df: pl.DataFrame) -> pl.DataFrame:
    return df.sort("bill_length_mm", descending=True, nulls_last=True).drop_nulls("bill_length_mm").head(10)


def seen_in_2007(df: pl.DataFrame) -> pl.DataFrame:
    found = df.filter(pl.col("year") == 2007, pl.col("island").is_in(["Torgersen", "Biscoe"]))
    return _count(found, "island", "species")


def unknown_sex(df: pl.DataFrame) -> pl.DataFrame:
    return _count(df.filter(pl.col("sex").is_null()), "species", "island")


def light_ones(df: pl.DataFrame) -> pl.DataFrame:
    return _count(df.filter(pl.col("body_mass_g").is_between(3000, 3500)), "species")


def per_island(df: pl.DataFrame) -> pl.DataFrame:
    return _count(df, "island")


def flippers(df: pl.DataFrame) -> pl.DataFrame:
    length = pl.col("flipper_length_mm")
    known = df.drop_nulls("sex")  # polars keeps a missing key as a group of its own
    return known.group_by("species", "sex").agg(mean=length.mean(), shortest=length.min(), longest=length.max())


def mass_by_year(df: pl.DataFrame) -> pl.DataFrame:
    mass = pl.col("body_mass_g")
    return df.group_by("year").agg(mean_g=mass.mean(), penguins=pl.len(), weighed=mass.count())


def many_adelies(df: pl.DataFrame) -> pl.DataFrame:
    return _count(df.filter(pl.col("species") == "Adelie"), "island").filter(pl.col("count") > 50)


def mass_by_species(df: pl.DataFrame) -> pl.DataFrame:
    mass = pl.col("body_mass_g")
    return df.group_by("species").agg(mean_kg=(mass / 1000).mean(), weighed=mass.count())


def where_they_live(df: pl.DataFrame) -> pl.DataFrame:
    return _count(df, "species", "island")


def neighbours_of_gentoo(df: pl.DataFrame) -> pl.DataFrame:
    homes = df.select("island", "species").unique()
    gentoo = homes.filter(pl.col("species") == "Gentoo")
    return homes.filter(pl.col("species") != "Gentoo").join(gentoo, on="island", how="semi")


def _count(df: pl.DataFrame, *columns: str) -> pl.DataFrame:
    return df.group_by(columns).agg(count=pl.len())


ANSWERS = {
    "heavy_chinstraps": heavy_chinstraps,
    "longest_bills": longest_bills,
    "seen_in_2007": seen_in_2007,
    "unknown_sex": unknown_sex,
    "light_ones": light_ones,
    "per_island": per_island,
    "flippers": flippers,
    "mass_by_year": mass_by_year,
    "many_adelies": many_adelies,
    "mass_by_species": mass_by_species,
    "where_they_live": where_they_live,
    "neighbours_of_gentoo": neighbours_of_gentoo,
}
