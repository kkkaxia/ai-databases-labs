// Ćw. 1.2 – 10 pingwinów o najdłuższym dziobie (bez braków pomiaru)
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species),
      (p)-[:LIVES_ON]->(i:Island)
WHERE p.bill_length_mm IS NOT NULL
RETURN s.name AS species, i.name AS island,
       p.bill_length_mm AS bill_length_mm
ORDER BY bill_length_mm DESC
LIMIT 10
