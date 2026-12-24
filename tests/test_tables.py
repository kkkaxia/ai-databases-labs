"""Reading the file, the schema, repeated rows, and means that depend on the mix of groups."""

import io
import statistics
from collections import Counter

import numpy as np
import pandas as pd
import pytest

from aidb import grouping, titanic, validation, with_pandas
from aidb.grouping import Group, Mean


def test_the_file_is_read_with_types_and_gaps(everyone):
    assert Counter(row["species"] for row in everyone) == {"Adelie": 152, "Gentoo": 124, "Chinstrap": 68}
    assert sum(row["sex"] is None for row in everyone) == 11
    assert [row["id"] for row in everyone if row["body_mass_g"] is None] == [4, 272]
    assert everyone[0] == {
        "id": 1,
        "species": "Adelie",
        "island": "Torgersen",
        "bill_length_mm": 39.1,
        "bill_depth_mm": 18.7,
        "flipper_length_mm": 181,
        "body_mass_g": 3750,
        "sex": "male",
        "year": 2007,
    }


def test_the_original_table_is_valid(everyone):
    assert validation.errors(validation.frame(everyone)) == {}


@pytest.mark.parametrize("name", validation.KINDS)
def test_one_planted_error_is_reported_in_its_row_and_place(name, ten):
    kind = validation.KINDS[name]
    spoiled = [*ten, kind.spoil(ten[4])] if name == "row repeated" else [*ten[:4], kind.spoil(ten[4]), *ten[5:]]
    row = 10 if name == "row repeated" else 4
    found = validation.errors(validation.frame(spoiled))
    if name == "mass 500 g too high":
        assert found == {}  # 4100 g is possible, no rule can tell
    else:
        assert set(found) == {row}
        assert kind.place in found[row]


def test_planting_spoils_as_many_rows_as_it_says(everyone):
    table, planted = validation.plant(everyone, 2, np.random.default_rng(0))
    assert Counter(error.kind for error in planted) == dict.fromkeys(validation.KINDS, 2)
    assert len(table) == len(everyone) + 2
    assert len({error.row for error in planted}) == len(planted)


def test_gaps_filled_with_a_median_create_repeated_rows():
    people = pd.DataFrame({"age": [30.0, None, 40.0, 20.0], "embarked": ["S", "S", "S", None]})
    assert not people.duplicated().any()
    assert titanic.fill_gaps(people).duplicated().sum() == 1


def test_a_changed_download_is_refused(monkeypatch, tmp_path):
    monkeypatch.setattr(titanic, "CACHE", tmp_path / "titanic.csv")
    monkeypatch.setattr(titanic.urllib.request, "urlopen", lambda *_, **__: io.BytesIO(b"survived\n1\n"))
    with pytest.raises(ValueError, match="not the expected file"):
        titanic.read()
    assert not (tmp_path / "titanic.csv").exists()


def test_correlation_agrees_with_the_standard_library(everyone):
    pairs = [(r["bill_length_mm"], r["bill_depth_mm"]) for r in everyone if r["bill_length_mm"] is not None]
    expected = statistics.correlation(*zip(*pairs, strict=True))
    assert grouping.correlation(with_pandas.load(everyone), "bill_length_mm", "bill_depth_mm") == pytest.approx(
        expected
    )


def test_means_by_year_agree_with_the_standard_library(everyone):
    masses = {}
    for row in everyone:
        if row["body_mass_g"] is not None:
            masses.setdefault((row["species"], row["year"]), []).append(row["body_mass_g"])
    groups = [Group(*key, statistics.mean(m), statistics.stdev(m), len(m)) for key, m in masses.items()]
    for year, mean in grouping.as_measured(groups).items():
        weighed = [mass for (_, y), found in masses.items() if y == year for mass in found]
        assert mean.value == pytest.approx(statistics.mean(weighed))
        assert mean.error == pytest.approx(statistics.stdev(weighed) / len(weighed) ** 0.5)


def test_same_mix_removes_a_change_made_only_by_the_mix():
    """Light ones weigh 1 and heavy ones 3 in both years. Only their numbers change: 3 and 1, then 1 and 3."""
    groups = [
        Group("light", 2007, 1, 0.2, 3),
        Group("heavy", 2007, 3, 0.2, 1),
        Group("light", 2008, 1, 0.2, 1),
        Group("heavy", 2008, 3, 0.2, 3),
    ]
    assert [mean.value for mean in grouping.as_measured(groups).values()] == [1.5, 2.5]
    mixed = grouping.same_mix(groups)
    assert [mean.value for mean in mixed.values()] == [2, 2]
    assert mixed[2007].error == pytest.approx((0.01 / 3 + 0.01) ** 0.5)
    assert grouping.change(Mean(10, 3), Mean(15, 4)) == Mean(5, 5)
