"""Answers counted in plain Python, without any library. The other tools are checked against them."""

from __future__ import annotations

from collections import Counter, defaultdict

from aidb.penguins import Row
from aidb.questions import QUESTIONS, Answer


def answers(rows: list[Row]) -> dict[str, Answer]:
    return {name: ANSWERS[name](rows) for name in QUESTIONS}


def heavy_chinstraps(rows: list[Row]) -> Answer:
    masses = [
        r["body_mass_g"]
        for r in rows
        if r["species"] == "Chinstrap" and r["island"] == "Dream" and (r["body_mass_g"] or 0) > 3500
    ]
    return [(len(masses), min(masses), max(masses))] if masses else []


def longest_bills(rows: list[Row]) -> Answer:
    measured = [r for r in rows if r["bill_length_mm"] is not None]
    measured.sort(key=lambda r: -r["bill_length_mm"])
    return [(r["species"], r["island"], r["bill_length_mm"]) for r in measured[:10]]


def seen_in_2007(rows: list[Row]) -> Answer:
    seen = [r for r in rows if r["year"] == 2007 and r["island"] in ("Torgersen", "Biscoe")]
    return _count(seen, "island", "species")


def unknown_sex(rows: list[Row]) -> Answer:
    return _count([r for r in rows if r["sex"] is None], "species", "island")


def light_ones(rows: list[Row]) -> Answer:
    return _count([r for r in rows if r["body_mass_g"] is not None and 3000 <= r["body_mass_g"] <= 3500], "species")


def per_island(rows: list[Row]) -> Answer:
    return _count(rows, "island")


def flippers(rows: list[Row]) -> Answer:
    known = [r for r in rows if r["sex"] is not None]
    lengths = _values(known, ("species", "sex"), "flipper_length_mm")
    return [(*key, sum(found) / len(found), min(found), max(found)) for key, found in lengths.items()]


def mass_by_year(rows: list[Row]) -> Answer:
    masses = _values(rows, ("year",), "body_mass_g")
    everyone = Counter(r["year"] for r in rows)
    return [(year, sum(found) / len(found), everyone[year], len(found)) for (year,), found in masses.items()]


def many_adelies(rows: list[Row]) -> Answer:
    adelies = _count([r for r in rows if r["species"] == "Adelie"], "island")
    return [(island, count) for island, count in adelies if count > 50]


def mass_by_species(rows: list[Row]) -> Answer:
    masses = _values(rows, ("species",), "body_mass_g")
    return [(species, sum(found) / len(found) / 1000, len(found)) for (species,), found in masses.items()]


def where_they_live(rows: list[Row]) -> Answer:
    return _count(rows, "species", "island")


def neighbours_of_gentoo(rows: list[Row]) -> Answer:
    shared = {r["island"] for r in rows if r["species"] == "Gentoo"}
    return sorted({(r["island"], r["species"]) for r in rows if r["island"] in shared and r["species"] != "Gentoo"})


def _count(rows: list[Row], *columns: str) -> Answer:
    counts = Counter(tuple(r[c] for c in columns) for r in rows)
    return [(*key, count) for key, count in counts.items()]


def _values(rows: list[Row], keys: tuple[str, ...], column: str) -> dict[tuple, list]:
    """Known values of a column in every group."""
    groups = defaultdict(list)
    for r in rows:
        if r[column] is not None:
            groups[tuple(r[k] for k in keys)].append(r[column])
    return groups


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
