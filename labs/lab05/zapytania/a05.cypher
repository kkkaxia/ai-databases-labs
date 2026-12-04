// Fragment grafu penguins w widoku Graph
MATCH path = (p:Penguin)-[:OF_SPECIES|LIVES_ON]->()
RETURN path LIMIT 50
