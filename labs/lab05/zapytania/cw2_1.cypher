// Ćw. 2.1 – liczba pingwinów na każdej wyspie, malejąco
MATCH (p:Penguin)-[:LIVES_ON]->(i:Island)
RETURN i.name AS island, count(p) AS cnt
ORDER BY cnt DESC
