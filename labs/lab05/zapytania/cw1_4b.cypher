// Ćw. 1.4 – liczba węzłów bez płci według gatunku i wyspy
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species),
      (p)-[:LIVES_ON]->(i:Island)
WHERE p.sex IS NULL
RETURN s.name AS species, i.name AS island, count(p) AS cnt
ORDER BY cnt DESC, species, island
