// Kontrola importu – liczba węzłów według etykiety
MATCH (n)
RETURN labels(n)[0] AS etykieta, count(*) AS liczba
ORDER BY liczba DESC
