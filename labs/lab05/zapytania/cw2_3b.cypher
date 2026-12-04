// Ćw. 2.3 – średnia masa ciała według gatunku i roku (zapytanie pomocnicze)
MATCH (p:Penguin)-[:OF_SPECIES]->(s:Species)
RETURN s.name AS species, p.year AS year,
       round(avg(p.body_mass_g), 2) AS avg_mass,
       count(p) AS cnt
ORDER BY species, year
