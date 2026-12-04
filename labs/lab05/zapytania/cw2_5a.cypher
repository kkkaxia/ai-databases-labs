// Ćw. 2.5 – lista wysp dla każdego gatunku (funkcja collect)
MATCH (s:Species)<-[:OF_SPECIES]-(:Penguin)
      -[:LIVES_ON]->(i:Island)
RETURN s.name AS species,
       collect(DISTINCT i.name) AS islands
ORDER BY species
