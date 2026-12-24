"""Draws the pictures for the table in the main README, and the graph for the banner.

python labs/cards.py

The numbers come from the saved results, so no database has to run.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from aidb import graph_picture, images, penguins, report, with_pandas
from aidb import style as kz

ROOT = Path(__file__).parents[1]
OUT = ROOT / "docs" / "cards"
SIZE = (6, 4)  # 900x600 at 150 dpi
X, Y = "bill_length_mm", "bill_depth_mm"


def card(name: str, draw) -> None:
    fig = plt.figure(figsize=SIZE)
    draw(fig)
    fig.savefig(OUT / f"{name}.jpg", dpi=150, pil_kwargs={"quality": 92})
    plt.close(fig)


def tables(fig: plt.Figure) -> None:
    ax = fig.add_axes((0.04, 0.05, 0.92, 0.9))
    table = with_pandas.load(penguins.read()).dropna(subset=[X])
    correlations = report.load(ROOT / "labs" / "01_tables")["bill_length_and_depth"]
    places = {"Adelie": (33, 21.9), "Chinstrap": (50.2, 21.9), "Gentoo": (52.5, 13.3)}
    for color, (species, group) in zip(kz.SERIES, table.groupby("species"), strict=False):
        ax.scatter(group[X], group[Y], s=26, color=color, alpha=0.35, linewidth=0)
        _line(ax, group, color=color, linewidth=4)
        ax.text(*places[species], f"{correlations[species]:+.2f}", color=color, fontsize=25, fontweight="semibold")
    _line(ax, table, color=kz.INK, linewidth=2.5, linestyle=(0, (5, 3)))
    ax.text(32, 13.3, f"all: {correlations['all']:+.2f}", fontsize=25, fontweight="semibold")
    ax.set(xlim=(31, 61), ylim=(12.6, 23.2))
    ax.set_axis_off()


def _line(ax, group, **options) -> None:
    slope, start = np.polyfit(group[X], group[Y], 1)
    ends = np.array([group[X].min(), group[X].max()])
    ax.plot(ends, start + slope * ends, **options)


def validation(fig: plt.Figure) -> None:
    ax = fig.add_axes((0.05, 0.13, 0.9, 0.72))
    people = report.load(ROOT / "labs" / "02_validation")["titanic"]
    shares = [people["survived_all"] * 100, people["survived_after_removal"] * 100]
    ax.bar([0, 1], shares, width=0.62, color=[kz.QUIET, kz.SERIES[1]])
    for x, share in enumerate(shares):
        ax.text(x, share + 1, f"{share:.1f}%", ha="center", fontsize=32, fontweight="semibold")
    left_over = people["people"] - people["removed_as_repeated"]
    ax.set_xticks(
        [0, 1], [f"{people['people']} people", f"{left_over} after drop_duplicates"], color=kz.INK, fontsize=17
    )
    ax.set(ylim=(0, 53), xlim=(-0.5, 1.5), yticks=[])
    ax.spines["left"].set_visible(False)
    _headline(fig, "Titanic passengers who survived")


def pictures(fig: plt.Figure) -> None:
    photos = images.photos()
    similarity = report.load(ROOT / "labs" / "03_images")["similarity_to_the_portrait"]
    portrait = photos["portrait"]
    shown = [(portrait, "photo"), (photos["cat"], similarity["a cat"]), (portrait[:, ::-1], similarity["mirrored"])]
    _headline(fig, "similarity to the photo, pixel by pixel")
    for i, (image, label) in enumerate(shown):
        ax = fig.add_axes((0.055 + i * 0.305, 0.32, 0.28, 0.42))
        ax.imshow(image)
        kz.frame(ax)
        text, style = (label, {"color": kz.MUTED}) if isinstance(label, str) else (f"{label:.2f}", {})
        ax.set_xlabel(text, fontsize=30, fontweight="semibold", labelpad=8, **({"color": kz.INK} | style))


def mongodb(fig: plt.Figure) -> None:
    ax = fig.add_axes((0.05, 0.13, 0.9, 0.82))
    saved = report.load(ROOT / "labs" / "04_mongodb")
    for key, label, color, place in (
        ("as_measured", "as measured", kz.SERIES[1], (2008.27, 4272)),
        ("same_mix", "same mix of species", kz.SERIES[0], (2007.45, 4166)),
    ):
        means = {int(year): mean for year, mean in saved["mean_mass_by_year"][key].items()}
        ax.plot(list(means), list(means.values()), color=color, marker="o", linewidth=5, markersize=13)
        for year, value in means.items():
            up = (key == "as_measured") == (year > 2007)  # in 2007 the measured mean is the lower one
            ax.annotate(f"{value:.0f}", (year, value), xytext=(0, 12 if up else -12), textcoords="offset points",
                        ha="center", va="bottom" if up else "top", color=color, fontsize=15)  # fmt: skip
        text = f"{label}, g\n{saved['change_between_years'][key]['2007 to 2008']['value']:+.0f} g in 2008"
        ax.text(*place, text, color=color, fontsize=18, fontweight="semibold", linespacing=1.2,
                va="bottom" if key == "as_measured" else "top")  # fmt: skip
    ax.set(xlim=(2006.85, 2009.15), ylim=(4095, 4318), yticks=[])
    ax.set_xticks([2007, 2008, 2009], [2007, 2008, 2009], fontsize=17, color=kz.INK)
    ax.spines["left"].set_visible(False)


def neo4j(fig: plt.Figure) -> None:
    graph_picture.draw(fig.add_axes((0.17, 0.02, 0.62, 0.96)), links(), size=14, text=17)


def comparison(fig: plt.Figure) -> None:
    ax = fig.add_axes((0.04, 0.04, 0.92, 0.78))
    gaps = report.load(ROOT / "comparison")["missing_values"]
    counts = {tool: gap["not_male"] for tool, gap in gaps.items()}
    for i, (tool, count) in enumerate(counts.items()):
        x, y = i % 2, i // 2
        color = kz.SERIES[0] if count == counts["pandas"] else kz.SERIES[1]
        ax.add_patch(Rectangle((x + 0.02, y + 0.03), 0.96, 0.94, color=color, linewidth=0))
        ax.text(
            x + 0.08,
            y + 0.24,
            "pandas, default types" if tool == "pandas" else tool,
            color="white",
            fontsize=17,
            va="center_baseline",
        )
        ax.text(x + 0.08, y + 0.66, f"{count}", color="white", fontsize=38, fontweight="semibold", va="center_baseline")
    ax.set(xlim=(0, 2), ylim=(2, 0))
    ax.set_axis_off()
    _headline(fig, 'penguins with sex other than "male"')


def _headline(fig: plt.Figure, text: str) -> None:
    fig.text(0.055, 0.87, text, fontsize=17, fontweight="semibold")


def links() -> list[tuple[str, str]]:
    return [(row["species"], row["island"]) for row in penguins.read()]


def banner_graph() -> None:
    """Dark version of the graph, the picture on the right side of the banner."""
    fig = plt.figure(figsize=(9.3, 5.4))
    graph_picture.draw(fig.add_axes((0.14, 0.05, 0.8, 0.9)), links(), size=11, text=14, navy=True)
    fig.savefig(ROOT / "docs" / "graph.png", dpi=200, facecolor=kz.INK)
    plt.close(fig)


def main() -> None:
    kz.use()
    OUT.mkdir(parents=True, exist_ok=True)
    card("01_tables", tables)
    card("02_validation", validation)
    card("03_images", pictures)
    card("04_mongodb", mongodb)
    card("05_neo4j", neo4j)
    card("comparison", comparison)
    banner_graph()


if __name__ == "__main__":
    main()
