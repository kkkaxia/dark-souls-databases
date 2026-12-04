// P05 (W2) – pięciu bossów z największą liczbą upuszczanych przedmiotów i lista tych przedmiotów
MATCH (b:Boss)-[:DROPS]->(i:Item)
WITH b, i
ORDER BY i.name
RETURN b.name AS boss, count(i) AS liczba,
       collect(i.name) AS przedmioty
ORDER BY liczba DESC, boss
LIMIT 5
