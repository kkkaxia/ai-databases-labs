// Ćw. 1.3 – te same pingwiny w podziale na wyspę i gatunek
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species),
      (p)-[:LIVES_ON]->(i:Island)
WHERE p.year = 2007 AND i.name IN ["Torgersen", "Biscoe"]
RETURN i.name AS island, s.name AS species, count(p) AS cnt
ORDER BY island, species
