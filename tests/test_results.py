"""The numbers in results.json, and therefore on the lab pages, must follow from the code."""

import runpy
from pathlib import Path

import pytest

from aidb import report

ROOT = Path(__file__).parents[1]
NEEDS = {
    "labs/01_tables": [],
    "labs/02_validation": [],
    "labs/03_images": [],
    "labs/04_mongodb": ["collection"],
    "labs/05_neo4j": ["driver"],
    "comparison": ["collection", "driver"],
}


@pytest.mark.parametrize("folder", NEEDS)
def test_running_a_lab_again_gives_the_saved_numbers(folder, tmp_path, request):
    for database in NEEDS[folder]:
        request.getfixturevalue(database)
    copy = tmp_path / "run.py"
    copy.write_text((ROOT / folder / "run.py").read_text(encoding="utf-8"), encoding="utf-8")
    runpy.run_path(str(copy), run_name="__main__")
    assert (tmp_path / "figure.png").stat().st_size > 10_000
    again, saved = _flat(report.load(tmp_path)), _flat(report.load(ROOT / folder))
    assert again.keys() == saved.keys()
    numbers = {name for name, value in saved.items() if isinstance(value, int | float)}
    assert {n: again[n] for n in numbers} == pytest.approx({n: saved[n] for n in numbers}, rel=0.003, abs=0.003)
    assert {n: v for n, v in again.items() if n not in numbers} == {n: v for n, v in saved.items() if n not in numbers}


def _flat(value, name=""):
    """Nested dictionaries and lists as one dictionary: {"found/species missing": 60}."""
    if isinstance(value, dict | list):
        items = value.items() if isinstance(value, dict) else enumerate(value)
        return {k: v for key, item in items for k, v in _flat(item, f"{name}/{key}").items()}
    return {name: value}
