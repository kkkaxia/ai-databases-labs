"""Reading the file, the schema, repeated rows, and means that depend on the mix of groups."""

import io
import statistics
from collections import Counter

import pandas as pd
import pytest

from aidb import grouping, missing, titanic, validation, with_pandas
from aidb.grouping import Group, Mean
from aidb.penguins import FILE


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
    if name in ("mass 500 g too high", "first two digits of mass swapped"):
        assert found == {}  # 3600 g becomes 4100 or 6300 g, which is possible, so no rule can tell
    else:
        assert set(found) == {row}
        assert kind.place in found[row]


def test_only_changed_rows_count_as_errors(ten):
    """Masses 3500, 3000 and 4400: swapping the first two digits gives 5300, 300 and again 4400."""
    table, wrong = validation.spoil(ten, "first two digits of mass swapped", [0, 2, 5])
    assert [table[number]["body_mass_g"] for number in (0, 2, 5)] == [5300, 300, 4400]
    assert wrong == {0, 2}


def test_swapped_digits_are_found_only_when_the_mass_becomes_impossible(ten):
    """The nine masses become 5300, 300, 400, 6300, 4400, 5300, 500, 600 and 6400. The fifth one was 4400 before."""
    count = validation.try_every_row(ten, "first two digits of mass swapped")
    assert (count.planted, count.found, count.false_alarms) == (8, 4, 0)


def test_damaged_titanic_loses_the_planted_row_and_a_real_person():
    """Rows 3 and 4 are two people who look alike. The second row is repeated by damage()."""
    people = pd.DataFrame({"sex": ["male", "female"] + ["male"] * 15, "age": [float(a) for a in range(17)]})
    people = people.assign(fare=1.0, embarked="S")
    people.loc[4, "age"] = people.loc[3, "age"]
    damaged = titanic.damage(people)
    left = titanic.first_cleaning(damaged)
    assert (len(damaged), len(left)) == (18, 15)  # one row without sex, one repeated on purpose, one person
    assert 4 not in left.index
    assert left.age.max() < 100


@pytest.mark.parametrize(("kind", "penguins"), [("str", 6), ("object", 6), ("category", 6), ("string", 4)])
def test_in_pandas_the_text_type_decides_what_is_not_male(kind, penguins, ten):
    """Four females and two penguins of unknown sex."""
    assert missing.not_male_by_text_type(with_pandas.load(ten))[kind] == penguins


def test_nullable_types_make_pandas_answer_like_polars():
    table = pd.read_csv(FILE, dtype_backend="numpy_nullable")
    assert len(table[table.sex != "male"]) == 165
    default = pd.read_csv(FILE)
    assert len(default[default.sex != "male"]) == 176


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
