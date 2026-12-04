// Ćw. 2.5 – ten sam wzorzec ścieżki w widoku Graph (10 ścieżek)
MATCH path = (:Species {name: "Gentoo"})<-[:OF_SPECIES]-(:Penguin)
      -[:LIVES_ON]->(i:Island)<-[:LIVES_ON]-(:Penguin)
      -[:OF_SPECIES]->(s2:Species)
WHERE s2.name <> "Gentoo"
RETURN path LIMIT 10
