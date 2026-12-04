// Ćw. 1.2 – sprawdzenie: sortowanie malejące bez warunku IS NOT NULL
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
RETURN s.name AS species, p.bill_length_mm AS bill_length_mm
ORDER BY bill_length_mm DESC
LIMIT 3
