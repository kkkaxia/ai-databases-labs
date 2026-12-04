// Ćw. 2.2 – długość płetwy dla par gatunek-płeć (bez braków płci)
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
WHERE p.sex IS NOT NULL
RETURN s.name AS species, p.sex AS sex,
       round(avg(p.flipper_length_mm), 2) AS avg_flipper,
       min(p.flipper_length_mm) AS min_flipper,
       max(p.flipper_length_mm) AS max_flipper,
       count(p) AS cnt
ORDER BY species, sex
