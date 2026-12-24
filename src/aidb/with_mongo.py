"""The questions in MongoDB: a penguin is one document, every answer is one aggregation pipeline."""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager

from pymongo import MongoClient, ReplaceOne
from pymongo.collection import Collection
from pymongo.errors import ServerSelectionTimeoutError

from aidb.penguins import Row
from aidb.questions import QUESTIONS, Answer

URI = os.environ.get("MONGODB_URI") or f"mongodb://localhost:{os.environ.get('MONGODB_PORT', '27017')}"


@contextmanager
def connect(name: str = "penguins") -> Iterator[Collection]:
    with MongoClient(URI, serverSelectionTimeoutMS=5000) as client:
        try:
            client.admin.command("ping")
        except ServerSelectionTimeoutError:
            raise ConnectionError(f"No MongoDB at {URI}. Start it with: docker compose up -d --wait") from None
        yield client["aidb"][name]


def load(collection: Collection, rows: list[Row]) -> None:
    """Make the collection equal to the rows. The row number is the key, so a second run adds nothing."""
    documents = [{"_id": row["id"]} | {k: v for k, v in row.items() if k != "id"} for row in rows]
    collection.bulk_write([ReplaceOne({"_id": d["_id"]}, d, upsert=True) for d in documents])
    collection.delete_many({"_id": {"$nin": [d["_id"] for d in documents]}})


def answers(collection: Collection) -> dict[str, Answer]:
    return {name: ask(collection, name) for name in QUESTIONS}


def ask(collection: Collection, name: str) -> Answer:
    return [tuple(d[c] for c in QUESTIONS[name].columns) for d in collection.aggregate(PIPELINES[name])]


def _count(*fields: str) -> list[dict]:
    """Stages that count documents in groups and give the group keys back as ordinary fields."""
    return [
        {"$group": {"_id": {f: f"${f}" for f in fields}, "count": {"$sum": 1}}},
        {"$project": {"_id": 0, "count": 1} | {f: f"$_id.{f}" for f in fields}},
    ]


PIPELINES: dict[str, list[dict]] = {
    "heavy_chinstraps": [
        {"$match": {"species": "Chinstrap", "island": "Dream", "body_mass_g": {"$gt": 3500}}},
        {
            "$group": {
                "_id": None,
                "count": {"$sum": 1},
                "lightest": {"$min": "$body_mass_g"},
                "heaviest": {"$max": "$body_mass_g"},
            }
        },
    ],
    "longest_bills": [
        {"$match": {"bill_length_mm": {"$ne": None}}},
        {"$sort": {"bill_length_mm": -1}},
        {"$limit": 10},
    ],
    "seen_in_2007": [
        {"$match": {"year": 2007, "island": {"$in": ["Torgersen", "Biscoe"]}}},
        *_count("island", "species"),
    ],
    "unknown_sex": [{"$match": {"sex": None}}, *_count("species", "island")],
    "light_ones": [{"$match": {"body_mass_g": {"$gte": 3000, "$lte": 3500}}}, *_count("species")],
    "per_island": _count("island"),
    "flippers": [
        {"$match": {"sex": {"$ne": None}}},
        {
            "$group": {
                "_id": {"species": "$species", "sex": "$sex"},
                "mean": {"$avg": "$flipper_length_mm"},
                "shortest": {"$min": "$flipper_length_mm"},
                "longest": {"$max": "$flipper_length_mm"},
            }
        },
        {"$set": {"species": "$_id.species", "sex": "$_id.sex"}},
    ],
    "mass_by_year": [
        {
            "$group": {
                "_id": "$year",
                "mean_g": {"$avg": "$body_mass_g"},
                "penguins": {"$sum": 1},
                # $avg skips missing values and $sum: 1 does not, so weighed penguins are counted separately
                "weighed": {"$sum": {"$cond": [{"$eq": ["$body_mass_g", None]}, 0, 1]}},
            }
        },
        {"$set": {"year": "$_id"}},
    ],
    "many_adelies": [{"$match": {"species": "Adelie"}}, *_count("island"), {"$match": {"count": {"$gt": 50}}}],
    "mass_by_species": [
        {"$match": {"body_mass_g": {"$ne": None}}},
        {
            "$group": {
                "_id": "$species",
                "mean_kg": {"$avg": {"$divide": ["$body_mass_g", 1000]}},
                "weighed": {"$sum": 1},
            }
        },
        {"$set": {"species": "$_id"}},
    ],
    "where_they_live": _count("species", "island"),
    "neighbours_of_gentoo": [
        {"$group": {"_id": "$island", "species": {"$addToSet": "$species"}}},
        {"$match": {"species": "Gentoo"}},
        {"$unwind": "$species"},
        {"$match": {"species": {"$ne": "Gentoo"}}},
        {"$set": {"island": "$_id"}},
    ],
}
