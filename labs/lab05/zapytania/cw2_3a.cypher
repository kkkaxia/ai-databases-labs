// Ćw. 2.3 – średnia masa ciała według roku obserwacji
MATCH (p:Penguin)
RETURN p.year AS year,
       round(avg(p.body_mass_g), 2) AS avg_mass,
       count(p) AS cnt, count(p.body_mass_g) AS cnt_mass
ORDER BY year
