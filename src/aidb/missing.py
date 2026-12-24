"""Four short expressions, written the first way that comes to mind, on a table with missing values.

Every function returns the same keys:
    not_male    rows where sex is not "male"
    longest     first bill length after sorting from the longest
    sex_groups  number of groups after grouping by sex
    mean_mass   mean body mass
"""

from __future__ import annotations

import pandas as pd
import polars as pl
from neo4j import Driver
from pymongo.collection import Collection


def in_pandas(df: pd.DataFrame) -> dict[str, float | None]:
    return {
        "not_male": len(df[df.sex != "male"]),
        "longest": df.sort_values("bill_length_mm", ascending=False).bill_length_mm.iloc[0],
        "sex_groups": df.groupby("sex").ngroups,
        "mean_mass": df.body_mass_g.mean(),
    }


def not_male_by_text_type(df: pd.DataFrame) -> dict[str, int]:
    """The first expression in pandas again: the answer depends on how the text column is stored."""
    types = ("str", "object", "category", "string")
    return {kind: len(df[df.sex.astype(kind) != "male"]) for kind in types}


def in_polars(df: pl.DataFrame) -> dict[str, float | None]:
    return {
        "not_male": df.filter(pl.col("sex") != "male").height,
        "longest": df.sort("bill_length_mm", descending=True)["bill_length_mm"][0],
        "sex_groups": df.group_by("sex").len().height,
        "mean_mass": df["body_mass_g"].mean(),
    }


def in_mongo(penguins: Collection) -> dict[str, float | None]:
    return {
        "not_male": penguins.count_documents({"sex": {"$ne": "male"}}),
        "longest": penguins.find_one(sort=[("bill_length_mm", -1)])["bill_length_mm"],
        "sex_groups": len(list(penguins.aggregate([{"$group": {"_id": "$sex"}}]))),
        "mean_mass": next(penguins.aggregate([{"$group": {"_id": None, "mean": {"$avg": "$body_mass_g"}}}]))["mean"],
    }


def in_neo4j(driver: Driver) -> dict[str, float | None]:
    def one(query: str) -> float | None:
        return driver.execute_query(query).records[0][0]

    return {
        "not_male": one('MATCH (p:Penguin) WHERE p.sex <> "male" RETURN count(p)'),
        "longest": one("MATCH (p:Penguin) RETURN p.bill_length_mm AS bill ORDER BY bill DESC LIMIT 1"),
        "sex_groups": one("MATCH (p:Penguin) WITH p.sex AS sex, count(p) AS penguins RETURN count(*)"),
        "mean_mass": one("MATCH (p:Penguin) RETURN avg(p.body_mass_g)"),
    }
