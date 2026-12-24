"""Lab 5: penguins as a graph. Needs a running Neo4j.

python labs/05_neo4j/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt

from aidb import graph_picture, penguins, plain, report, with_neo4j
from aidb import style as kz
from aidb.questions import agreement

HERE = Path(__file__).parent
PATHS = """
MATCH (:Species {name: "Gentoo"})<-[:OF_SPECIES]-(:Penguin)-[:LIVES_ON]->(:Island)
      <-[:LIVES_ON]-(:Penguin)-[:OF_SPECIES]->(s:Species)
WHERE s.name <> "Gentoo"
RETURN count(*)"""


def main() -> None:
    kz.use()
    rows = penguins.read()
    with with_neo4j.connect() as driver:
        with_neo4j.load(driver, rows)
        with_neo4j.load(driver, rows)
        nodes = driver.execute_query("MATCH (n:Penguin|Species|Island) RETURN count(n)").records[0][0]
        relations = driver.execute_query("MATCH (:Penguin)-[r]->() RETURN count(r)").records[0][0]
        correct = agreement(plain.answers(rows), with_neo4j.answers(driver))
        links = with_neo4j.links(driver)
        paths = driver.execute_query(PATHS).records[0][0]

    fig, ax = plt.subplots(figsize=(11, 6))
    graph_picture.draw(ax, links)
    kz.title(
        ax,
        "Only Adelies share an island with Gentoos",
        "Every dot is a penguin with two relations: to its species on the left and to its island on the right.",
    )
    kz.save(fig, HERE / "figure.png")
    report.save(
        HERE,
        {
            "nodes_after_two_imports": nodes,
            "relations_after_two_imports": relations,
            "correct_answers": sum(correct.values()),
            "penguins_on_biscoe": {s: links.count((s, "Biscoe")) for s in ("Adelie", "Gentoo")},
            "paths_from_gentoo_to_neighbours": paths,
        },
    )


if __name__ == "__main__":
    main()
