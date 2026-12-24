"""Titanic passengers from the seaborn collection: what happens when repeated rows are dropped.

The table has no names and no ticket numbers, so two people of the same sex, age and fare look like one repeated row.
The file is downloaded once and is not stored in the repository, because its licence is not stated.
"""

from __future__ import annotations

import hashlib
import io
import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/71e2436a092d714350de0fc409ca8a8714e7e78f/titanic.csv"
SHA256 = "81787d320d7f7b03df935e91de8bd19e11d45c5bbcab86ef4d4a76dc91b7d4f2"
CACHE = Path.home() / ".cache" / "aidb" / "titanic.csv"
COLUMNS = ["survived", "pclass", "sex", "age", "sibsp", "parch", "fare", "embarked"]


def read() -> pd.DataFrame:
    """The eight columns used in the lab, 891 people."""
    if not CACHE.exists():
        with urllib.request.urlopen(URL, timeout=30) as answer:
            data = answer.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError(f"{URL} is not the expected file")
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_bytes(data)
    return pd.read_csv(io.BytesIO(CACHE.read_bytes()))[COLUMNS]


def fill_gaps(df: pd.DataFrame) -> pd.DataFrame:
    """Median age and the most common port, as in the first version of the lab."""
    return df.fillna({"age": df.age.median(), "embarked": df.embarked.mode()[0]})


def damage(df: pd.DataFrame) -> pd.DataFrame:
    """The copy used in the first version of the lab: four wrong values and the second row repeated at the end."""
    dirty = df.copy()
    dirty.loc[0, "embarked"] = "X"
    dirty.loc[5, "age"] = 250.0
    dirty.loc[10, "fare"] = -50.0
    dirty.loc[15, "sex"] = "unknown"
    return pd.concat([dirty, dirty.iloc[[1]]], ignore_index=True)


def first_cleaning(dirty: pd.DataFrame) -> pd.DataFrame:
    """What the first version did with that copy, up to drop_duplicates."""
    known = dirty.assign(
        sex=dirty.sex.where(dirty.sex != "unknown"),
        embarked=dirty.embarked.where(dirty.embarked != "X"),
        age=dirty.age.where(~(dirty.age > 100)),
        fare=dirty.fare.where(~(dirty.fare < 0)),
    )
    return known.dropna(subset="sex").drop_duplicates()
