MATCH (:Place {name: $place})<-[:FOUND_IN]-(i:Item)-[:OF_TYPE]->(t:ItemType)
RETURN i.name AS item, t.name AS type
ORDER BY item
