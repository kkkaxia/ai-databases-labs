// Ćw. 1.4 – węzły bez płci i bez żadnego pomiaru
MATCH (p:Penguin)
WHERE p.sex IS NULL AND p.bill_length_mm IS NULL
  AND p.bill_depth_mm IS NULL AND p.flipper_length_mm IS NULL
  AND p.body_mass_g IS NULL
RETURN count(p) AS cnt
