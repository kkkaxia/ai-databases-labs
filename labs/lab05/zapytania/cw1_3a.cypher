// Ćw. 1.3 – pingwiny zaobserwowane w 2007 roku na wyspie Torgersen lub Biscoe
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species),
      (p)-[:LIVES_ON]->(i:Island)
WHERE p.year = 2007 AND i.name IN ["Torgersen", "Biscoe"]
RETURN s.name AS species, i.name AS island, p.year AS year,
       p.sex AS sex, p.body_mass_g AS body_mass_g
ORDER BY island, species
