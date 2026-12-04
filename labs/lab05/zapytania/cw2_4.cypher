// Ćw. 2.4 – wyspy z ponad 50 pingwinami gatunku Adelie (WITH i WHERE)
MATCH (p:Penguin)-[:OF_SPECIES]->(:Species {name: "Adelie"}),
      (p)-[:LIVES_ON]->(i:Island)
WITH i.name AS island, count(p) AS cnt
WHERE cnt > 50
RETURN island, cnt
ORDER BY cnt DESC
