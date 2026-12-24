"""Ten penguins with answers counted by hand, and connections to the databases.

Without a running database its tests are skipped. On GitHub they fail instead, so a green result there means that
MongoDB and Neo4j were really asked.
"""

import os

import pytest

from aidb import penguins, with_mongo, with_neo4j

TEN = [
    ("Adelie", "Torgersen", 39.0, 18.0, 180, 3500, "male", 2007),
    ("Adelie", "Torgersen", None, None, None, None, None, 2007),
    ("Adelie", "Dream", 37.0, 17.0, 190, 3000, "female", 2008),
    ("Adelie", "Biscoe", 40.0, 19.0, 200, 4000, "male", 2007),
    ("Chinstrap", "Dream", 50.0, 19.5, 195, 3600, "female", 2008),
    ("Chinstrap", "Dream", 52.0, 20.0, 205, 4400, "male", 2009),
    ("Chinstrap", "Dream", 45.0, 17.5, 185, 3500, "female", 2009),
    ("Gentoo", "Biscoe", 48.0, 14.5, 210, 5000, "female", 2007),
    ("Gentoo", "Biscoe", 55.0, 16.0, 230, 6000, "male", 2009),
    ("Gentoo", "Biscoe", 47.0, 14.0, 215, 4600, None, 2008),
]


@pytest.fixture
def ten() -> list[penguins.Row]:
    return [{"id": i} | dict(zip(penguins.TYPES, values, strict=True)) for i, values in enumerate(TEN, 1)]


@pytest.fixture(scope="session")
def everyone() -> list[penguins.Row]:
    return penguins.read()


@pytest.fixture(scope="session")
def collection(request):
    return _open(with_mongo.connect("penguins_test"), request)


@pytest.fixture(scope="session")
def driver(request):
    return _open(with_neo4j.connect(), request)


def _open(connection, request):
    try:
        opened = connection.__enter__()
    except ConnectionError as error:
        if os.environ.get("CI"):
            raise
        pytest.skip(str(error))
    request.addfinalizer(lambda: connection.__exit__(None, None, None))
    return opened
