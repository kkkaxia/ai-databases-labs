"""Lab 1: one table in pandas and polars, and a correlation that changes its sign.

python labs/01_tables/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from aidb import missing, penguins, plain, report, with_pandas, with_polars
from aidb import style as kz
from aidb.grouping import correlation
from aidb.questions import agreement

HERE = Path(__file__).parent
X, Y = "bill_length_mm", "bill_depth_mm"
LABELS = {"Adelie": (33, 21.6), "Chinstrap": (52.4, 21.3), "Gentoo": (54.6, 14)}


def draw(df, overall: float) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for color, (species, group) in zip(kz.SERIES, df.dropna(subset=[X]).groupby("species"), strict=False):
        ax.scatter(group[X], group[Y], s=26, color=color, alpha=0.55, linewidth=0)
        _line(ax, group, color, 2.6)
        ax.text(*LABELS[species], f"{species}  {correlation(group, X, Y):+.2f}", color=color, fontweight="semibold")
    _line(ax, df.dropna(subset=[X]), kz.INK, 1.8, linestyle=(0, (5, 3)))
    ax.text(54.6, 15, f"all together  {overall:+.2f}", color=kz.INK, fontweight="semibold")
    ax.set(xlabel="bill length, mm", ylabel="bill depth, mm", xlim=(31.5, 61), ylim=(12.7, 22.2))
    kz.title(
        ax,
        "Within a species, longer bills are deeper",
        "342 measured penguins. Together the correlation is negative: Gentoos have long and shallow bills.",
    )
    return fig


def _line(ax, group, color: str, width: float, **options) -> None:
    slope, start = np.polyfit(group[X], group[Y], 1)
    ends = np.array([group[X].min(), group[X].max()])
    ax.plot(ends, start + slope * ends, color=color, linewidth=width, **options)


def main() -> None:
    kz.use()
    rows = penguins.read()
    expected = plain.answers(rows)
    pandas_table, polars_table = with_pandas.load(rows), with_polars.load(rows)

    overall = correlation(pandas_table, X, Y)
    kz.save(draw(pandas_table, overall), HERE / "figure.png")
    report.save(
        HERE,
        {
            "penguins": len(rows),
            "measured": int(pandas_table.body_mass_g.notna().sum()),
            "correct_answers": {
                "pandas": sum(agreement(expected, with_pandas.answers(pandas_table)).values()),
                "polars": sum(agreement(expected, with_polars.answers(polars_table)).values()),
            },
            "missing_values": {"pandas": missing.in_pandas(pandas_table), "polars": missing.in_polars(polars_table)},
            "not_male_in_pandas_by_text_type": missing.not_male_by_text_type(pandas_table),
            "bill_length_and_depth": {"all": overall}
            | {species: correlation(group, X, Y) for species, group in pandas_table.groupby("species")},
        },
    )


if __name__ == "__main__":
    main()
