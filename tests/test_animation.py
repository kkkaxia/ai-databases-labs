"""The numbers in docs/penguins.gif, in its description and in results.json must be the same."""

import json
import re
import runpy
from itertools import pairwise
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest
from PIL import Image

from aidb import grouping, penguins, report, with_pandas
from aidb import style as kz

ROOT = Path(__file__).parents[1]
LAB = ROOT / "labs" / "01_tables"
SAVED = report.load(LAB)["bill_length_and_depth"]
X, Y = "bill_length_mm", "bill_depth_mm"


@pytest.fixture(scope="module")
def animate() -> dict:
    return runpy.run_path(str(LAB / "animate.py"))


@pytest.fixture(scope="module")
def table():
    return with_pandas.load(penguins.read()).dropna(subset=[X, Y])


def test_the_line_through_three_points_counted_by_hand():
    points = with_pandas.load([{"x": 0, "y": 0}, {"x": 2, "y": 1}, {"x": 1, "y": 2}, {"x": None, "y": 9}])
    ends, heights = grouping.trend(points, "x", "y")
    assert ends.tolist() == [0, 2]
    assert heights.tolist() == pytest.approx([0.5, 1.5])


def test_every_line_goes_the_way_of_its_correlation(table):
    groups = {"all": table} | dict(iter(table.groupby("species")))
    assert groups.keys() == SAVED.keys()
    for name, group in groups.items():
        _, (left, right) = grouping.trend(group, X, Y)
        assert (right < left) == (SAVED[name] < 0) == (name == "all")


def test_no_label_covers_a_point_or_leaves_the_picture(animate, table):
    plt.switch_backend("agg")  # as in animate.py, a window on a dense screen doubles the size
    kz.use()
    fig = animate["frame"](table, 1, 1, 1, 1)
    fig.canvas.draw()
    ax = fig.axes[0]
    points = ax.transData.transform(table[[X, Y]].to_numpy(float))
    radius = np.sqrt(26) / 2 * fig.dpi / 72
    boxes = [text.get_window_extent() for text in ax.texts]
    plt.close(fig)
    assert len(boxes) == 2 * len(SAVED)
    for box in boxes:
        near = np.clip(points, (box.x0, box.y0), (box.x1, box.y1))
        assert np.hypot(*(points - near).T).min() > radius
        assert box.x0 > 0 and box.y0 > 0 and box.x1 < 900 and box.y1 < 600


def test_the_file_was_drawn_from_the_saved_numbers(animate):
    with Image.open(ROOT / "docs" / "penguins.gif") as picture:
        assert json.loads(picture.info["comment"]) == {name: f"{value:+.2f}" for name, value in SAVED.items()}
        assert picture.size == (900, 600)
        times = []
        for number in range(picture.n_frames):
            picture.seek(number)
            times.append(picture.info["duration"])
    assert times == [time for _, time in animate["steps"]()]
    assert sum(times) <= 12_000


def test_lines_only_grow_and_the_first_frame_has_the_result(animate):
    shares = [share for share, _ in animate["steps"]()]
    assert shares[0] == shares[-1] == (1, 1, 1, 1)
    assert all(a <= b for before, after in pairwise(shares[1:]) for a, b in zip(before, after, strict=True))


@pytest.mark.parametrize("page", ["README.md", "README.pl.md", "labs/01_tables/README.md"])
def test_the_description_of_the_animation_has_the_saved_numbers(page):
    text = (ROOT / page).read_text(encoding="utf-8")
    description = re.search(r'penguins\.gif" alt="([^"]+)"', text)[1].replace(",", ".")
    assert re.findall(r"[+-]\d\.\d\d", description) == [f"{value:+.2f}" for value in SAVED.values()]
