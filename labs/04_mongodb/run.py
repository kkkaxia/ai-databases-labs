"""Lab 4: penguins as documents. Needs a running MongoDB.

python labs/04_mongodb/run.py
"""

from dataclasses import asdict, astuple
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
from pymongo.collection import Collection

from aidb import grouping, penguins, plain, report, with_mongo
from aidb import style as kz
from aidb.questions import agreement

HERE = Path(__file__).parent
GROUPS = [
    {"$match": {"body_mass_g": {"$ne": None}}},
    {
        "$group": {
            "_id": {"species": "$species", "year": "$year"},
            "mean": {"$avg": "$body_mass_g"},
            "deviation": {"$stdDevSamp": "$body_mass_g"},
            "count": {"$sum": 1},
        }
    },
    {"$sort": {"_id": 1}},
]


def mass_by_species_and_year(collection: Collection) -> list[grouping.Group]:
    return [
        grouping.Group(d["_id"]["species"], d["_id"]["year"], d["mean"], d["deviation"], d["count"])
        for d in collection.aggregate(GROUPS)
    ]


def lighter_than_3000(collection: Collection) -> dict[str, int]:
    """The same condition as a filter and as an expression. An expression treats null as less than any number."""
    return {
        "filter": collection.count_documents({"body_mass_g": {"$lt": 3000}}),
        "expression": collection.count_documents({"$expr": {"$lt": ["$body_mass_g", 3000]}}),
    }


def draw(measured: dict[int, float], mixed: dict[int, float], gentoo_share: dict[int, float]) -> plt.Figure:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 5), width_ratios=[1.7, 1], gridspec_kw={"wspace": 0.16})
    years = list(measured)
    for means, label, color, above in (
        (measured, "as measured", kz.SERIES[1], True),
        (mixed, "same mix of species\nevery year", kz.SERIES[0], False),
    ):
        left.plot(years, list(means.values()), color=color, marker="o", linewidth=2.6)
        for i, (year, value) in enumerate(means.items()):
            up = above if i else not above  # in the first year the measured mean is the lower one
            left.annotate(f"{value:.0f}", (year, value), xytext=(0, 11 if up else -11), textcoords="offset points",
                          ha="center", va="bottom" if up else "top", color=color, fontweight="semibold")  # fmt: skip
        left.annotate(label, (years[-1], means[years[-1]]), xytext=(20, 10 if above else -10),
                      textcoords="offset points", va="center", color=color, fontweight="semibold")  # fmt: skip
    left.set(xlim=(2006.8, 2010.1), ylim=(4085, 4300), ylabel="mean body mass, g")
    left.set_xticks(years)
    kz.tag(left, "mean mass of a penguin", y=1.02)

    shares = [gentoo_share[year] * 100 for year in years]
    right.bar([str(y) for y in years], shares, width=0.55, color=kz.SERIES[2])
    for x, share in enumerate(shares):
        right.text(x, share + 0.8, f"{share:.0f}%", ha="center", fontsize=13, fontweight="semibold")
    right.set(yticks=[], ylim=(0, 46))
    right.spines["left"].set_visible(False)
    right.tick_params(axis="x", colors=kz.INK)
    kz.tag(right, "gentoos among weighed penguins", y=1.02)
    raw, corrected = (means[2008] - means[2007] for means in (measured, mixed))
    kz.heading(
        fig,
        "The mean grew in 2008 because more Gentoos were weighed",
        f"Change from 2007 to 2008: {raw:.0f} g as measured, {corrected:.0f} g with the same mix of species in both.",
        x=left.get_position().x0,
        y=0.99,
    )
    return fig


def main() -> None:
    kz.use()
    rows = penguins.read()
    with with_mongo.connect() as collection:
        with_mongo.load(collection, rows)
        with_mongo.load(collection, rows)
        documents = collection.count_documents({})
        correct = agreement(plain.answers(rows), with_mongo.answers(collection))
        groups = mass_by_species_and_year(collection)
        light = lighter_than_3000(collection)

    means = {"as_measured": grouping.as_measured(groups), "same_mix": grouping.same_mix(groups)}
    values = {key: {year: mean.value for year, mean in found.items()} for key, found in means.items()}
    weighed = {year: sum(g.count for g in groups if g.year == year) for year in means["as_measured"]}
    gentoo_share = {g.year: g.count / weighed[g.year] for g in groups if g.species == "Gentoo"}
    kz.save(draw(values["as_measured"], values["same_mix"], gentoo_share), HERE / "figure.png")
    report.save(
        HERE,
        {
            "documents_after_two_imports": documents,
            "correct_answers": sum(correct.values()),
            "mean_mass_by_year": values,
            "change_between_years": {
                key: {
                    f"{first} to {second}": asdict(grouping.change(found[first], found[second]))
                    for first, second in combinations(found, 2)
                }
                for key, found in means.items()
            },
            "gentoo_share": gentoo_share,
            "mass_by_species_and_year": [astuple(g) for g in groups],
            "lighter_than_3000_g": light,
        },
    )


if __name__ == "__main__":
    main()
