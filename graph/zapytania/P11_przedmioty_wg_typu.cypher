// P11 (W5) – liczba przedmiotów każdego typu
MATCH (i:Item)-[:OF_TYPE]->(t:ItemType)
RETURN t.name AS typ, count(i) AS przedmioty
ORDER BY przedmioty DESC, typ
