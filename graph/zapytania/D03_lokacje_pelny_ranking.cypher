// D03 (kontrola P02) – pełny ranking lokacji według liczby przedmiotów, bez LIMIT (remisy na 5. miejscu)
MATCH (l:Location)<-[:FOUND_IN]-(i:Item)
RETURN l.name AS lokacja, count(DISTINCT i) AS przedmioty
ORDER BY przedmioty DESC, lokacja
