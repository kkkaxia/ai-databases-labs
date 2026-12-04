// Ćw. 1.1 – liczba pingwinów Chinstrap z wyspy Dream o masie powyżej 3500 g
MATCH (p:Penguin)-[:OF_SPECIES]->(:Species {name: "Chinstrap"}),
      (p)-[:LIVES_ON]->(:Island {name: "Dream"})
WHERE p.body_mass_g > 3500
RETURN count(p) AS cnt
