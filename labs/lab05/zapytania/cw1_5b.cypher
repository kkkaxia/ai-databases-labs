// Ćw. 1.5 – liczba pingwinów o masie od 3000 do 3500 g według gatunku
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
WHERE p.body_mass_g >= 3000 AND p.body_mass_g <= 3500
RETURN s.name AS species, count(p) AS cnt
ORDER BY cnt DESC
