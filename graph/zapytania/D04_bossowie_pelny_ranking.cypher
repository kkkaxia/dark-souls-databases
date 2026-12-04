// D04 (kontrola P05) – pełny ranking bossów według liczby przedmiotów w nagrodach, bez LIMIT (remisy)
MATCH (b:Boss)-[:DROPS]->(i:Item)
RETURN b.name AS boss, count(i) AS liczba
ORDER BY liczba DESC, boss
