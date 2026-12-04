// Ćw. 1.4 – węzły Penguin bez informacji o płci
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species),
      (p)-[:LIVES_ON]->(i:Island)
WHERE p.sex IS NULL
RETURN s.name AS species, i.name AS island, p.year AS year,
       p.bill_length_mm AS bill_length_mm, p.body_mass_g AS body_mass_g
ORDER BY species, island
