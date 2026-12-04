// Ćw. 1.1 – pingwiny Chinstrap z wyspy Dream o masie ciała powyżej 3500 g
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species {name: "Chinstrap"}),
      (p)-[:LIVES_ON]->(i:Island {name: "Dream"})
WHERE p.body_mass_g > 3500
RETURN s.name AS species, i.name AS island, p.sex AS sex,
       p.body_mass_g AS body_mass_g
ORDER BY body_mass_g DESC
