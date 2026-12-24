"""The questions in Neo4j: species and islands are nodes, and penguins connect them."""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager

from neo4j import Driver, GraphDatabase
from neo4j.exceptions import ServiceUnavailable

from aidb.penguins import Row
from aidb.questions import QUESTIONS, Answer

URI = os.environ.get("NEO4J_URI") or f"bolt://localhost:{os.environ.get('NEO4J_BOLT_PORT', '7687')}"

CONSTRAINTS = [
    "CREATE CONSTRAINT penguin_id IF NOT EXISTS FOR (p:Penguin) REQUIRE p.id IS UNIQUE",
    "CREATE CONSTRAINT species_name IF NOT EXISTS FOR (s:Species) REQUIRE s.name IS UNIQUE",
    "CREATE CONSTRAINT island_name IF NOT EXISTS FOR (i:Island) REQUIRE i.name IS UNIQUE",
]
CLEAR = "MATCH (n) WHERE n:Penguin OR n:Species OR n:Island DETACH DELETE n"
IMPORT = """
UNWIND $rows AS row
MERGE (s:Species {name: row.species})
MERGE (i:Island {name: row.island})
MERGE (p:Penguin {id: row.id})
SET p.bill_length_mm = row.bill_length_mm, p.bill_depth_mm = row.bill_depth_mm,
    p.flipper_length_mm = row.flipper_length_mm, p.body_mass_g = row.body_mass_g,
    p.sex = row.sex, p.year = row.year
MERGE (p)-[:OF_SPECIES]->(s)
MERGE (p)-[:LIVES_ON]->(i)
"""


@contextmanager
def connect() -> Iterator[Driver]:
    with GraphDatabase.driver(URI, auth=None, connection_timeout=5) as driver:
        try:
            driver.verify_connectivity()
        except ServiceUnavailable:
            raise ConnectionError(f"No Neo4j at {URI}. Start it with: docker compose up -d --wait") from None
        yield driver


def load(driver: Driver, rows: list[Row]) -> None:
    """Replace the penguin graph in one transaction. Nodes with other labels stay as they are."""
    for constraint in CONSTRAINTS:
        driver.execute_query(constraint)
    with driver.session() as session, session.begin_transaction() as tx:
        tx.run(CLEAR).consume()
        tx.run(IMPORT, rows=rows).consume()
        tx.commit()


def answers(driver: Driver) -> dict[str, Answer]:
    return {name: ask(driver, name) for name in QUESTIONS}


def links(driver: Driver) -> list[tuple[str, str]]:
    """Species and island of every penguin."""
    query = """
        MATCH (s:Species)<-[:OF_SPECIES]-(p:Penguin)-[:LIVES_ON]->(i:Island)
        RETURN s.name AS species, i.name AS island ORDER BY p.id"""
    return [(record["species"], record["island"]) for record in driver.execute_query(query).records]


def ask(driver: Driver, name: str) -> Answer:
    records = driver.execute_query(QUERIES[name]).records
    return [tuple(record[c] for c in QUESTIONS[name].columns) for record in records]


QUERIES = {
    "heavy_chinstraps": """
        MATCH (:Species {name: "Chinstrap"})<-[:OF_SPECIES]-(p:Penguin)-[:LIVES_ON]->(:Island {name: "Dream"})
        WHERE p.body_mass_g > 3500
        RETURN count(p) AS count, min(p.body_mass_g) AS lightest, max(p.body_mass_g) AS heaviest""",
    "longest_bills": """
        MATCH (s:Species)<-[:OF_SPECIES]-(p:Penguin)-[:LIVES_ON]->(i:Island)
        WHERE p.bill_length_mm IS NOT NULL
        RETURN s.name AS species, i.name AS island, p.bill_length_mm AS bill_length_mm
        ORDER BY bill_length_mm DESC LIMIT 10""",
    "seen_in_2007": """
        MATCH (s:Species)<-[:OF_SPECIES]-(p:Penguin {year: 2007})-[:LIVES_ON]->(i:Island)
        WHERE i.name IN ["Torgersen", "Biscoe"]
        RETURN i.name AS island, s.name AS species, count(p) AS count""",
    "unknown_sex": """
        MATCH (s:Species)<-[:OF_SPECIES]-(p:Penguin)-[:LIVES_ON]->(i:Island)
        WHERE p.sex IS NULL
        RETURN s.name AS species, i.name AS island, count(p) AS count""",
    "light_ones": """
        MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
        WHERE 3000 <= p.body_mass_g <= 3500
        RETURN s.name AS species, count(p) AS count""",
    "per_island": """
        MATCH (p:Penguin)-[:LIVES_ON]->(i:Island)
        RETURN i.name AS island, count(p) AS count""",
    "flippers": """
        MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
        WHERE p.sex IS NOT NULL
        RETURN s.name AS species, p.sex AS sex, avg(p.flipper_length_mm) AS mean,
               min(p.flipper_length_mm) AS shortest, max(p.flipper_length_mm) AS longest""",
    "mass_by_year": """
        MATCH (p:Penguin)
        RETURN p.year AS year, avg(p.body_mass_g) AS mean_g, count(p) AS penguins, count(p.body_mass_g) AS weighed""",
    "many_adelies": """
        MATCH (:Species {name: "Adelie"})<-[:OF_SPECIES]-(p:Penguin)-[:LIVES_ON]->(i:Island)
        WITH i.name AS island, count(p) AS count
        WHERE count > 50
        RETURN island, count""",
    "mass_by_species": """
        MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
        RETURN s.name AS species, avg(p.body_mass_g / 1000.0) AS mean_kg, count(p.body_mass_g) AS weighed""",
    "where_they_live": """
        MATCH (s:Species)<-[:OF_SPECIES]-(p:Penguin)-[:LIVES_ON]->(i:Island)
        RETURN s.name AS species, i.name AS island, count(p) AS count""",
    "neighbours_of_gentoo": """
        MATCH (:Species {name: "Gentoo"})<-[:OF_SPECIES]-(:Penguin)-[:LIVES_ON]->(i:Island)
              <-[:LIVES_ON]-(:Penguin)-[:OF_SPECIES]->(s:Species)
        WHERE s.name <> "Gentoo"
        RETURN DISTINCT i.name AS island, s.name AS species""",
}
