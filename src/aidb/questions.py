"""The questions that every tool has to answer, and the comparison of two answers."""

from __future__ import annotations

import math
from dataclasses import dataclass

Answer = list[tuple]


@dataclass(frozen=True)
class Question:
    text: str
    columns: tuple[str, ...]
    ordered: bool = False  # does the order of rows belong to the answer


QUESTIONS = {
    "heavy_chinstraps": Question(
        "Chinstraps from Dream above 3500 g: how many, the lightest, the heaviest", ("count", "lightest", "heaviest")
    ),
    "longest_bills": Question(
        "Ten longest bills, from the longest", ("species", "island", "bill_length_mm"), ordered=True
    ),
    "seen_in_2007": Question("Seen in 2007 on Torgersen or Biscoe", ("island", "species", "count")),
    "unknown_sex": Question("Penguins of unknown sex", ("species", "island", "count")),
    "light_ones": Question("Body mass from 3000 to 3500 g, both ends included", ("species", "count")),
    "per_island": Question("Penguins on each island", ("island", "count")),
    "flippers": Question("Flipper length by species and sex", ("species", "sex", "mean", "shortest", "longest")),
    "mass_by_year": Question("Mean mass in each year", ("year", "mean_g", "penguins", "weighed")),
    "many_adelies": Question("Islands with more than 50 Adelies", ("island", "count")),
    "mass_by_species": Question("Mean mass of a species in kilograms", ("species", "mean_kg", "weighed")),
    "where_they_live": Question("Which species lives where", ("species", "island", "count")),
    "neighbours_of_gentoo": Question("Species that share an island with Gentoo", ("island", "species")),
}


def same(question: Question, first: Answer, second: Answer) -> bool:
    """Equal rows, numbers to nine digits. The order counts only where the question asks for it."""
    if not question.ordered:
        first, second = sorted(first), sorted(second)
    return len(first) == len(second) and all(map(_same_row, first, second))


def agreement(expected: dict[str, Answer], given: dict[str, Answer]) -> dict[str, bool]:
    return {name: same(question, expected[name], given[name]) for name, question in QUESTIONS.items()}


def _same_row(first: tuple, second: tuple) -> bool:
    return len(first) == len(second) and all(map(_same_value, first, second))


def _same_value(first, second) -> bool:
    if isinstance(first, str) or first is None or isinstance(second, str) or second is None:
        return first == second
    return math.isclose(first, second, rel_tol=1e-9)
