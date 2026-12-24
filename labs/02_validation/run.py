"""Lab 2: a schema that finds planted errors, and rows that only look repeated.

python labs/02_validation/run.py
"""

from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from aidb import penguins, report, titanic, validation
from aidb import style as kz

HERE = Path(__file__).parent
TABLES, EACH = 20, 3  # tables with random errors, errors of every kind in each table


def planted_and_found(rows: list[penguins.Row]) -> tuple[Counter, Counter, int]:
    """How many errors were planted and found, by kind, and how many correct rows were reported."""
    planted, found, false_alarms = Counter(), Counter(), 0
    for seed in range(TABLES):
        table, spoiled = validation.plant(rows, EACH, np.random.default_rng(seed))
        reported = validation.errors(table)
        for error in spoiled:
            planted[error.kind] += 1
            found[error.kind] += validation.KINDS[error.kind].place in reported.get(error.row, ())
        false_alarms += len(set(reported) - {error.row for error in spoiled})
    return planted, found, false_alarms


def passengers() -> dict[str, float]:
    everyone = titanic.read()
    left = everyone.drop_duplicates()
    removed = everyone[everyone.duplicated()]
    return {
        "people": len(everyone),
        "removed_as_repeated": len(removed),
        "removed_with_unknown_age": int(removed.age.isna().sum()),
        "survived_all": everyone.survived.mean(),
        "survived_after_removal": left.survived.mean(),
        "repeated_again_after_filling_gaps": int(titanic.fill_gaps(left).duplicated().sum()),
    }


def draw(planted: Counter, found: Counter, people: dict[str, float]) -> plt.Figure:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 5.6), width_ratios=[1.5, 1], gridspec_kw={"wspace": 0.12})
    missed = [kind for kind in planted if found[kind] < planted[kind]]
    names = [kind for kind in planted if kind not in missed] + missed
    kz.hbar(left, names, [found[kind] for kind in names], fmt=f"{{:.0f}} of {planted[names[0]]}")
    left.set_xlim(0, planted[names[0]] * 1.22)
    kz.tag(left, "planted errors that the schema found")

    shares = [people["survived_all"] * 100, people["survived_after_removal"] * 100]
    right.bar([0, 1], shares, width=0.5, color=[kz.QUIET, kz.SERIES[1]])
    for x, share in enumerate(shares):
        right.text(x, share + 0.8, f"{share:.1f}%", ha="center", fontsize=17, fontweight="semibold")
    left_over = people["people"] - people["removed_as_repeated"]
    right.set_xticks(
        [0, 1], [f"all {people['people']} people", f"{left_over} people after\ndropping repeated rows"], color=kz.INK
    )
    right.set(ylim=(0, 48), yticks=[], xlim=(-0.6, 1.6))
    right.spines["left"].set_visible(False)
    kz.tag(right, "titanic passengers who survived", dark=False)
    kz.heading(
        fig,
        "Rules catch impossible values, and people who look alike are not repeated rows",
        f"Left: {TABLES} tables with {EACH} errors of every kind. Right: drop_duplicates on a table without names.",
        x=-0.042,
        y=0.95,
    )
    return fig


def main() -> None:
    kz.use()
    rows = penguins.read()
    planted, found, false_alarms = planted_and_found(rows)
    people = passengers()
    kz.save(draw(planted, found, people), HERE / "figure.png")
    report.save(
        HERE,
        {
            "errors_in_the_original_table": len(validation.errors(validation.frame(rows))),
            "planted": planted,
            "found": found,
            "correct_rows_reported": false_alarms,
            "titanic": people,
        },
    )


if __name__ == "__main__":
    main()
