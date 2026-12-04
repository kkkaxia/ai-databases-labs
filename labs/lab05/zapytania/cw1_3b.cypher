// Ćw. 1.3 – liczba pingwinów z 2007 roku z wysp Torgersen i Biscoe
MATCH (p:Penguin)-[:LIVES_ON]->(i:Island)
WHERE p.year = 2007 AND i.name IN ["Torgersen", "Biscoe"]
RETURN count(p) AS cnt
