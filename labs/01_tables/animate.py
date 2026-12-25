"""Draws docs/penguins.gif: one falling line for all penguins, then a rising line for every species.

python labs/01_tables/animate.py

The points come from data/penguins.csv and the correlations from results.json, so no database has to run.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from PIL import Image

from aidb import penguins, report, with_pandas
from aidb import style as kz
from aidb.grouping import trend

HERE = Path(__file__).parent
OUT = HERE.parents[1] / "docs" / "penguins.gif"
X, Y = "bill_length_mm", "bill_depth_mm"
WIDTH, HEIGHT, DPI = 900, 600, 150
SPECIES = ["Adelie", "Chinstrap", "Gentoo"]
PLACES = {"all": (31.6, 13.1), "Adelie": (31.6, 21.85), "Chinstrap": (54.6, 21.2), "Gentoo": (54.6, 13.1)}
MOVES = 8  # frames in which one line grows
FIRST, START, MOVE, FALLING, SPECIES_DONE, LAST = 1500, 700, 70, 1500, 500, 3000  # how long they stay, milliseconds


def shown() -> dict[str, str]:
    """The numbers in the picture, also saved as a comment in the file."""
    return {name: f"{value:+.2f}" for name, value in report.load(HERE)["bill_length_and_depth"].items()}


def frame(table, together: float, *species: float) -> plt.Figure:
    """How much of the common line and of the line of each species is already drawn, from 0 to 1."""
    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI)
    title = "Within a species, longer bills are deeper" if any(species) else "All together, longer bills look shallower"
    fig.text(0.04, 0.905, title, fontsize=17, fontweight="semibold")
    fig.text(0.04, 0.845, f"correlation of bill length and depth, {len(table)} penguins", fontsize=12, color=kz.MUTED)
    ax = fig.add_axes((0.075, 0.095, 0.895, 0.715))
    done = dict(zip(SPECIES, species, strict=True))
    for name, color in zip(SPECIES, kz.SERIES, strict=False):
        group = table[table.species == name]
        look = {"color": _mix(kz.QUIET, color, done[name]), "alpha": 0.9 - 0.3 * done[name]}
        ax.scatter(group[X], group[Y], s=26, linewidth=0, **look)
    _line(ax, table, together, color=kz.INK, linewidth=2.6, linestyle=(0, (5, 3)))
    _label(ax, "all", "all together", together, kz.INK)
    for name, color in zip(SPECIES, kz.SERIES, strict=False):
        _line(ax, table[table.species == name], done[name], color=color, linewidth=4.2)
        _label(ax, name, name, done[name], color)
    ax.set(xlim=(31, 61.5), ylim=(12.7, 23.7), xticks=[], yticks=[])
    ax.set_xlabel("bill length", fontsize=12, labelpad=6)
    ax.set_ylabel("bill depth", fontsize=12, labelpad=6)
    return fig


def _mix(start: str, end: str, share: float) -> np.ndarray:
    return (1 - share) * np.array(to_rgb(start)) + share * np.array(to_rgb(end))


def _line(ax, group, share: float, **options) -> None:
    if share:
        ends = [np.array([first, first + share * (last - first)]) for first, last in trend(group, X, Y)]
        ax.plot(*ends, **options)


def _label(ax, key: str, name: str, share: float, color: str) -> None:
    """Name and correlation. They appear when the line is complete."""
    if share == 1:
        x, y = PLACES[key]
        ax.text(x, y + 1.12, name, color=color, fontsize=13, fontweight="semibold")
        ax.text(x, y, shown()[key], color=color, fontsize=23, fontweight="semibold")


def steps() -> list[tuple[tuple[float, ...], int]]:
    """Arguments of every frame and how long it stays."""
    grow = [(i + 1) / MOVES for i in range(MOVES)]
    result = [((1, 1, 1, 1), FIRST), ((0, 0, 0, 0), START)]  # some readers show only the first frame: it has the result
    result += [((share, 0, 0, 0), MOVE if share < 1 else FALLING) for share in grow]
    for i in range(len(SPECIES)):
        before, after = (1,) * i, (0,) * (len(SPECIES) - 1 - i)
        result += [((1, *before, share, *after), MOVE if share < 1 else SPECIES_DONE) for share in grow]
    return result[:-1] + [((1, 1, 1, 1), LAST)]


def draw(path: Path = OUT) -> list[int]:
    """Save the animation and return how long its frames stay, in milliseconds."""
    table = with_pandas.load(penguins.read()).dropna(subset=[X, Y])
    pictures, times = [], [time for _, time in steps()]
    for shares, _ in steps():
        fig = frame(table, *shares)
        fig.canvas.draw()
        pictures.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB"))
        plt.close(fig)
    colors = Image.new("RGB", (WIDTH, len(pictures) * HEIGHT))
    for i, picture in enumerate(pictures):
        colors.paste(picture, (0, i * HEIGHT))
    palette = colors.quantize(256, dither=Image.Dither.NONE)
    frames = [picture.quantize(palette=palette, dither=Image.Dither.NONE) for picture in pictures]
    values, paper = frames[0].getpalette(), 3 * frames[0].getpixel((0, 0))
    values[paper : paper + 3] = pictures[0].getpixel((0, 0))  # quantize shifts it, the cards in the README are exact
    for picture in frames:
        picture.putpalette(values)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=times, loop=0, comment=json.dumps(shown()))
    return times


def main() -> None:
    plt.switch_backend("agg")  # a window on a dense screen would double the size
    kz.use()
    times = draw()
    print(f"{OUT.name}: {len(times)} frames, {sum(times) / 1000:.1f} s, {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
