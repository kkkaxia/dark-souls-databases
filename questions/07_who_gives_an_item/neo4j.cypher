MATCH (:Item|Gear {name: $item})<-[g:GIVES]-(b:Boss)-[:FOUGHT_IN]->(p:Place)
RETURN b.name AS boss, p.name AS place, g.how AS how
ORDER BY boss, how
