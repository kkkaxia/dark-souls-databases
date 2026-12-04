// D07 (kontrola P14b) – pełny ranking lokacji według liczby przedmiotów wspólnych z Anor Londo, bez LIMIT (remisy)
MATCH (:Location {name: "Anor Londo"})<-[:FOUND_IN]-(i:Item)-[:FOUND_IN]->(l:Location)
RETURN l.name AS lokacja, count(i) AS wspolne
ORDER BY wspolne DESC, lokacja
