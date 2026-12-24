"""Loading the same penguins again must not multiply them. Needs running databases."""

from aidb import with_mongo, with_neo4j


def test_second_load_leaves_the_same_documents(collection, ten):
    with_mongo.load(collection, ten)
    with_mongo.load(collection, ten)
    assert collection.count_documents({}) == 10
    with_mongo.load(collection, ten[:3])
    assert sorted(d["_id"] for d in collection.find()) == [1, 2, 3]


def test_second_load_leaves_the_same_graph(driver, ten):
    with_neo4j.load(driver, ten)
    with_neo4j.load(driver, ten)
    assert _one(driver, "MATCH (n:Penguin|Species|Island) RETURN count(n)") == 10 + 3 + 3
    assert _one(driver, "MATCH (:Penguin)-[r]->() RETURN count(r)") == 20


def test_loading_keeps_nodes_with_other_labels(driver, ten):
    driver.execute_query("CREATE (:AidbTestNote)")
    try:
        with_neo4j.load(driver, ten)
        assert _one(driver, "MATCH (n:AidbTestNote) RETURN count(n)") == 1
    finally:
        driver.execute_query("MATCH (n:AidbTestNote) DELETE n")


def test_links_name_the_species_and_the_island_of_every_penguin(driver, ten):
    with_neo4j.load(driver, ten)
    assert with_neo4j.links(driver) == [(row["species"], row["island"]) for row in ten]


def _one(driver, query):
    return driver.execute_query(query).records[0][0]
