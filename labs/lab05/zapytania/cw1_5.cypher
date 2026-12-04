// Ćw. 1.5 – masa ciała od 3000 do 3500 g (włącznie), rosnąco
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
WHERE p.body_mass_g >= 3000 AND p.body_mass_g <= 3500
RETURN s.name AS species, p.sex AS sex, p.body_mass_g AS body_mass_g
ORDER BY body_mass_g
