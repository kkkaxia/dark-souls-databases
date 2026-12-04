// P08 (W3) – pięć lokacji z największą sumą dusz za bossów (NG) i liczba bossów
MATCH (b:Boss)-[:GUARDS]->(l:Location)
RETURN l.name AS lokacja, sum(b.souls_ng) AS suma_dusz,
       count(b) AS bossowie
ORDER BY suma_dusz DESC, lokacja
LIMIT 5
