# Lab 5: a graph in Neo4j

Species and islands are nodes. Every penguin is a node with two relations, `OF_SPECIES` and `LIVES_ON`.

![Penguins as dots between three species on the left and three islands on the right](figure.png)

## Who shares an island with Gentoo?

The question is a path: from the species to its penguins, to their island, and back to other penguins.

```cypher
MATCH (:Species {name: "Gentoo"})<-[:OF_SPECIES]-(:Penguin)-[:LIVES_ON]->(i:Island)
      <-[:LIVES_ON]-(:Penguin)-[:OF_SPECIES]->(s:Species)
WHERE s.name <> "Gentoo"
RETURN DISTINCT i.name AS island, s.name AS species
```

The answer is one row: Adelie, on Biscoe. The database reaches it by 5456 paths, one for each pair of the 124 Gentoos and the 44 Adelies
there. Without `DISTINCT` all of them would come back.

## Things to watch

- The import script came from the assignment, so it is not in the history of this repository. It created penguins with `CREATE`, and a
  second import would double them. Now the row number is a unique key. After two imports there are 350 nodes (344 penguins, 3 species, 3 islands) and 688 relations.
- Sorting from the longest bill, Neo4j puts missing values first. The query needs `IS NOT NULL`, which the first version already had.

All twelve answers agree with plain Python.

## Code

[`with_neo4j.py`](../../src/aidb/with_neo4j.py) and [`graph_picture.py`](../../src/aidb/graph_picture.py). Start the database and run the lab:

```bash
docker compose up -d --wait
python labs/05_neo4j/run.py
```

Loading removes all nodes `Penguin`, `Species` and `Island` from the database and writes them again.
