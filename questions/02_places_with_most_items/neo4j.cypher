MATCH (p:Place)
WITH p.name AS place, COUNT { (p)<-[:FOUND_IN]-() } AS items, COUNT { (p)<-[:FOUGHT_IN]-() } AS bosses
WITH collect({place: place, items: items, bosses: bosses}) AS rows
UNWIND rows AS row
WITH row, 1 + size([other IN rows WHERE other.items > row.items]) AS rank
WHERE rank <= $top
RETURN row.place AS place, row.items AS items, row.bosses AS bosses, rank
ORDER BY rank, place
