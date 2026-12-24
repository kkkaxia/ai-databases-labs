"""Every tool gets the same ten penguins and has to give the answers counted by hand."""

import pytest

from aidb import missing, plain, with_mongo, with_neo4j, with_pandas, with_polars
from aidb.questions import QUESTIONS, agreement, same

BY_HAND = {
    "heavy_chinstraps": [(2, 3600, 4400)],
    "longest_bills": [
        ("Gentoo", "Biscoe", 55.0),
        ("Chinstrap", "Dream", 52.0),
        ("Chinstrap", "Dream", 50.0),
        ("Gentoo", "Biscoe", 48.0),
        ("Gentoo", "Biscoe", 47.0),
        ("Chinstrap", "Dream", 45.0),
        ("Adelie", "Biscoe", 40.0),
        ("Adelie", "Torgersen", 39.0),
        ("Adelie", "Dream", 37.0),
    ],
    "seen_in_2007": [("Biscoe", "Adelie", 1), ("Biscoe", "Gentoo", 1), ("Torgersen", "Adelie", 2)],
    "unknown_sex": [("Adelie", "Torgersen", 1), ("Gentoo", "Biscoe", 1)],
    "light_ones": [("Adelie", 2), ("Chinstrap", 1)],
    "per_island": [("Biscoe", 4), ("Dream", 4), ("Torgersen", 2)],
    "flippers": [
        ("Adelie", "female", 190, 190, 190),
        ("Adelie", "male", 190, 180, 200),
        ("Chinstrap", "female", 190, 185, 195),
        ("Chinstrap", "male", 205, 205, 205),
        ("Gentoo", "female", 210, 210, 210),
        ("Gentoo", "male", 230, 230, 230),
    ],
    "mass_by_year": [(2007, 12500 / 3, 4, 3), (2008, 11200 / 3, 3, 3), (2009, 13900 / 3, 3, 3)],
    "many_adelies": [],
    "mass_by_species": [("Adelie", 3.5, 3), ("Chinstrap", 11.5 / 3, 3), ("Gentoo", 5.2, 3)],
    "where_they_live": [
        ("Adelie", "Biscoe", 1),
        ("Adelie", "Dream", 1),
        ("Adelie", "Torgersen", 2),
        ("Chinstrap", "Dream", 3),
        ("Gentoo", "Biscoe", 3),
    ],
    "neighbours_of_gentoo": [("Biscoe", "Adelie")],
}
TOOLS = ["pandas", "polars", "MongoDB", "Neo4j"]


@pytest.fixture(params=TOOLS)
def tool(request):
    """Two functions of a tool, both take rows: answers to the questions and the treatment of missing values."""
    if request.param == "pandas":
        return _pair(with_pandas.load, with_pandas.answers, missing.in_pandas)
    if request.param == "polars":
        return _pair(with_polars.load, with_polars.answers, missing.in_polars)
    module, fixture, gaps = {
        "MongoDB": (with_mongo, "collection", missing.in_mongo),
        "Neo4j": (with_neo4j, "driver", missing.in_neo4j),
    }[request.param]
    database = request.getfixturevalue(fixture)

    def load(rows):
        module.load(database, rows)
        return database

    return _pair(load, module.answers, gaps)


def _pair(load, answers, gaps):
    return lambda rows: answers(load(rows)), lambda rows: gaps(load(rows))


def test_plain_python_gives_the_answers_counted_by_hand(ten):
    assert agreement(BY_HAND, plain.answers(ten)) == dict.fromkeys(QUESTIONS, True)


def test_a_tool_gives_the_answers_counted_by_hand(tool, ten):
    answers, _ = tool
    assert agreement(BY_HAND, answers(ten)) == dict.fromkeys(QUESTIONS, True)


def test_a_tool_agrees_with_plain_python_on_all_penguins(tool, everyone):
    answers, _ = tool
    assert agreement(plain.answers(everyone), answers(everyone)) == dict.fromkeys(QUESTIONS, True)


def test_missing_values(tool, ten, request):
    """Four females and two penguins of unknown sex: 6 when unknown counts as "not male", 4 when it does not."""
    _, gaps = tool
    name = request.node.callspec.params["tool"]
    null_is_a_value = name in ("pandas", "MongoDB")
    assert gaps(ten) == {
        "not_male": 6 if null_is_a_value else 4,
        "longest": 55.0 if null_is_a_value else None,
        "sex_groups": 2 if name == "pandas" else 3,
        "mean_mass": pytest.approx(37600 / 9),
    }


def test_comparison_of_answers_notices_a_difference():
    islands, bills = QUESTIONS["per_island"], QUESTIONS["longest_bills"]
    assert same(islands, [("Dream", 4), ("Biscoe", 3)], [("Biscoe", 3), ("Dream", 4)])
    assert not same(islands, [("Dream", 4)], [("Dream", 5)])
    assert not same(islands, [("Dream", 4)], [("Dream", 4), ("Biscoe", 3)])
    first, second = ("Gentoo", "Biscoe", 55.0), ("Adelie", "Dream", 37.0)
    assert not same(bills, [first, second], [second, first])
