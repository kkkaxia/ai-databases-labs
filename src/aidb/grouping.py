"""Calculations that show what happens when groups of different kinds are mixed."""

from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass

import numpy as np
import pandas as pd


def correlation(df: pd.DataFrame, x: str, y: str) -> float:
    """Pearson correlation of two columns, rows with a missing value left out."""
    known = df[[x, y]].dropna().to_numpy(float)
    a, b = (known - known.mean(axis=0)).T
    return float(a @ b / np.sqrt((a @ a) * (b @ b)))


def trend(df: pd.DataFrame, x: str, y: str) -> tuple[np.ndarray, np.ndarray]:
    """Both ends of the least squares line, from the smallest x to the largest."""
    known = df[[x, y]].dropna()
    slope, start = np.polyfit(known[x], known[y], 1)
    ends = np.array([known[x].min(), known[x].max()])
    return ends, start + slope * ends


@dataclass(frozen=True)
class Group:
    """Weighed penguins of one species in one year."""

    species: str
    year: int
    mean: float
    deviation: float  # sample standard deviation
    count: int


@dataclass(frozen=True)
class Mean:
    value: float
    error: float  # standard error


def as_measured(groups: list[Group]) -> dict[int, Mean]:
    """Mean of every year over all penguins weighed in it."""
    result = {}
    for year, found in _by_year(groups).items():
        n = sum(g.count for g in found)
        mean = sum(g.mean * g.count for g in found) / n
        squares = sum((g.count - 1) * g.deviation**2 + g.count * (g.mean - mean) ** 2 for g in found)
        result[year] = Mean(mean, math.sqrt(squares / (n - 1) / n))
    return result


def same_mix(groups: list[Group]) -> dict[int, Mean]:
    """Mean of every year as if each species had the same share in it, equal to its share in all years together."""
    everyone, share = sum(g.count for g in groups), defaultdict(float)
    for g in groups:
        share[g.species] += g.count / everyone
    return {
        year: Mean(
            sum(share[g.species] * g.mean for g in found),
            math.sqrt(sum((share[g.species] * g.deviation) ** 2 / g.count for g in found)),
        )
        for year, found in _by_year(groups).items()
    }


def change(first: Mean, second: Mean) -> Mean:
    """Second minus first, with the standard error of the difference."""
    return Mean(second.value - first.value, math.hypot(first.error, second.error))


def _by_year(groups: list[Group]) -> dict[int, list[Group]]:
    return {year: [g for g in groups if g.year == year] for year in sorted({g.year for g in groups})}
