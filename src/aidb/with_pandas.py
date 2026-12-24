"""The questions in pandas."""

from __future__ import annotations

import pandas as pd

from aidb.penguins import Row
from aidb.questions import QUESTIONS, Answer


def load(rows: list[Row]) -> pd.DataFrame:
    return pd.DataFrame(rows)


def answers(df: pd.DataFrame) -> dict[str, Answer]:
    return {name: _tuples(ANSWERS[name](df)[list(QUESTIONS[name].columns)]) for name in QUESTIONS}


def _tuples(table: pd.DataFrame) -> Answer:
    return list(table.itertuples(index=False, name=None))


def heavy_chinstraps(df: pd.DataFrame) -> pd.DataFrame:
    found = df[(df.species == "Chinstrap") & (df.island == "Dream") & (df.body_mass_g > 3500)]
    return (
        found.groupby("species")
        .agg(count=("id", "size"), lightest=("body_mass_g", "min"), heaviest=("body_mass_g", "max"))
        .reset_index()
    )


def longest_bills(df: pd.DataFrame) -> pd.DataFrame:
    return df.dropna(subset="bill_length_mm").nlargest(10, "bill_length_mm")


def seen_in_2007(df: pd.DataFrame) -> pd.DataFrame:
    return _count(df[(df.year == 2007) & df.island.isin(["Torgersen", "Biscoe"])], "island", "species")


def unknown_sex(df: pd.DataFrame) -> pd.DataFrame:
    return _count(df[df.sex.isna()], "species", "island")


def light_ones(df: pd.DataFrame) -> pd.DataFrame:
    return _count(df[df.body_mass_g.between(3000, 3500)], "species")


def per_island(df: pd.DataFrame) -> pd.DataFrame:
    return _count(df, "island")


def flippers(df: pd.DataFrame) -> pd.DataFrame:
    # rows of unknown sex drop out here, because groupby skips missing keys unless told otherwise
    lengths = df.groupby(["species", "sex"]).flipper_length_mm
    return lengths.agg(mean="mean", shortest="min", longest="max").reset_index()


def mass_by_year(df: pd.DataFrame) -> pd.DataFrame:
    masses = df.groupby("year").body_mass_g
    return masses.agg(mean_g="mean", penguins="size", weighed="count").reset_index()


def many_adelies(df: pd.DataFrame) -> pd.DataFrame:
    counts = _count(df[df.species == "Adelie"], "island")
    return counts[counts["count"] > 50]


def mass_by_species(df: pd.DataFrame) -> pd.DataFrame:
    kilograms = df.assign(kg=df.body_mass_g / 1000)
    return kilograms.groupby("species").kg.agg(mean_kg="mean", weighed="count").reset_index()


def where_they_live(df: pd.DataFrame) -> pd.DataFrame:
    return _count(df, "species", "island")


def neighbours_of_gentoo(df: pd.DataFrame) -> pd.DataFrame:
    homes = df[["island", "species"]].drop_duplicates()
    gentoo = homes[homes.species == "Gentoo"][["island"]]
    return homes[homes.species != "Gentoo"].merge(gentoo, on="island")


def _count(df: pd.DataFrame, *columns: str) -> pd.DataFrame:
    return df.groupby(list(columns)).size().rename("count").reset_index()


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
