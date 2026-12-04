// Kontrola importu – liczba relacji według typu
MATCH ()-[r]->()
RETURN type(r) AS relacja, count(r) AS liczba
