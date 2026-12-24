MATCH (:Boss {name: $boss})-[:GIVES]->(i:Item)-[:FOUND_IN]->(p:Place)<-[:FOUGHT_IN]-(other:Boss)
WHERE other.name <> $boss
WITH DISTINCT other, p, i ORDER BY i.name
RETURN other.name AS boss, p.name AS place, collect(i.name) AS items
ORDER BY boss
