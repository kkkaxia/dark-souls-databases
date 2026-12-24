MATCH (i:Item)-[:OF_TYPE]->(t:ItemType)
RETURN t.name AS type, count(i) AS items
ORDER BY items DESC, type
