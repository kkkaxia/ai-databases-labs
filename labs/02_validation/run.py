"""Lab 2: which errors a schema finds, and rows that only look repeated.

python labs/02_validation/run.py
"""

from dataclasses import asdict
from pathlib import Path

import matplotlib.pyplot as plt

from aidb import penguins, report, titanic, validation
from aidb import style as kz
from aidb.validation import Count

HERE = Path(__file__).parent


def passengers() -> dict[str, float]:
    """drop_duplicates on the original table, where every row is another person."""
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


def first_version() -> dict[str, float]:
    """The same step as the first version made it, on a copy damaged on purpose."""
    damaged = titanic.damage(titanic.read())
    left = titanic.first_cleaning(damaged)
    return {
        "rows": len(damaged),
        "rows_left": len(left),
        "survived_before": damaged.survived.mean(),
        "survived_after": left.survived.mean(),
        "repeated_again_after_filling_gaps": int(titanic.fill_gaps(left).duplicated().sum()),
    }


def draw(counts: dict[str, Count], people: dict[str, float]) -> plt.Figure:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 5.9), width_ratios=[1.5, 1], gridspec_kw={"wspace": 0.12})
    shares = {kind: count.found / count.planted for kind, count in counts.items()}
    kz.hbar(left, shares, shares.values(), fmt="")
    for y, (kind, count) in enumerate(counts.items()):
        text = "every row" if shares[kind] == 1 else f"{count.found} of {count.planted} rows"
        left.text(shares[kind] + 0.012, y, text, va="center_baseline", fontfamily=kz.MONO, fontsize=10)
    left.set_xlim(0, 1.22)
    kz.tag(left, "rows in which the schema found the error")

    survived = [people["survived_all"] * 100, people["survived_after_removal"] * 100]
    right.bar([0, 1], survived, width=0.5, color=[kz.QUIET, kz.SERIES[1]])
    for x, share in enumerate(survived):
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
        "Left: every error made once in every measured row. "
        "Right: drop_duplicates on the original table, which has no names.",
        x=-0.042,
        y=0.95,
    )
    return fig


def main() -> None:
    kz.use()
    rows = penguins.read()
    counts = {kind: validation.try_every_row(rows, kind) for kind in validation.KINDS}
    people = passengers()
    kz.save(draw(counts, people), HERE / "figure.png")
    report.save(
        HERE,
        {
            "errors_in_the_original_table": len(validation.errors(validation.frame(rows))),
            "errors_made_in_every_measured_row": {kind: asdict(count) for kind, count in counts.items()},
            "kinds": len(counts),
            "kinds_found_in_every_row": sum(count.found == count.planted for count in counts.values()),
            "titanic": people,
            "titanic_in_the_first_version": first_version(),
        },
    )


if __name__ == "__main__":
    main()
