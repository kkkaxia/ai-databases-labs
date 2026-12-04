// Ćw. 2.5 – gatunki występujące na tej samej wyspie co Gentoo (wzorzec ścieżki)
MATCH (:Species {name: "Gentoo"})<-[:OF_SPECIES]-(:Penguin)
      -[:LIVES_ON]->(i:Island)<-[:LIVES_ON]-(:Penguin)
      -[:OF_SPECIES]->(s2:Species)
WHERE s2.name <> "Gentoo"
RETURN DISTINCT i.name AS island, s2.name AS species
