"""The penguin graph as a picture: species on the left, islands on the right, one dot for every penguin between them."""

from __future__ import annotations

from collections import Counter

import numpy as np
from matplotlib.axes import Axes
from matplotlib.collections import LineCollection

from aidb import style as kz

ON_PAPER = {"Adelie": kz.SERIES[0], "Chinstrap": kz.SERIES[1], "Gentoo": kz.SERIES[2]}
ON_NAVY = {"Adelie": "#8ea2ee", "Chinstrap": "#ff8a3d", "Gentoo": "#35c7a4"}
SPECIES_Y = {"Chinstrap": 2.55, "Adelie": 1.5, "Gentoo": 0.35}
ISLANDS_Y = {"Dream": 2.35, "Torgersen": 1.45, "Biscoe": 0.45}
LEFT, RIGHT = 0.12, 1.88


def draw(ax: Axes, links: list[tuple[str, str]], *, size: float = 13, text: float = 13, navy: bool = False) -> None:
    """links: species and island of every penguin. The place of a dot inside its group means nothing."""
    colors, ink = (ON_NAVY, "white") if navy else (ON_PAPER, kz.INK)
    counts = Counter(links)
    rng = np.random.default_rng(5)
    top = 2.95
    for species, island in sorted(counts, key=lambda link: -(SPECIES_Y[link[0]] + ISLANDS_Y[link[1]])):
        count = counts[species, island]
        y = np.linspace(top, top - count * 0.0075, count)
        x = rng.uniform(0.9, 1.1, count)
        top = y[-1] - 0.1
        dots = list(zip(x, y, strict=True))
        lines = [[(LEFT, SPECIES_Y[species]), dot] for dot in dots] + [
            [dot, (RIGHT, ISLANDS_Y[island])] for dot in dots
        ]
        ax.add_collection(LineCollection(lines, colors=colors[species], linewidths=0.35, alpha=0.4))
        ax.scatter(x, y, s=size, color=colors[species], linewidth=0, zorder=3)
    for names, x, align in ((SPECIES_Y, LEFT, "right"), (ISLANDS_Y, RIGHT, "left")):
        for name, y in names.items():
            ax.scatter(x, y, s=size * 14, color=colors.get(name, ink), zorder=4)
            ax.annotate(name, (x, y), xytext=(-text if align == "right" else text, 0), textcoords="offset points",
                        ha=align, va="center_baseline", fontsize=text, fontweight="semibold", color=ink)  # fmt: skip
    ax.set(xlim=(-0.35, 2.35), ylim=(-0.05, 3.05))
    ax.set_axis_off()
