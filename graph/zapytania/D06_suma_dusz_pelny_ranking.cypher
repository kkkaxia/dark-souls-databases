// D06 (kontrola P08) – pełny ranking lokacji według sumy dusz bossów w NG, bez LIMIT (remisy)
MATCH (b:Boss)-[:GUARDS]->(l:Location)
RETURN l.name AS lokacja, sum(b.souls_ng) AS suma_dusz, count(b) AS bossowie
ORDER BY suma_dusz DESC, lokacja
