MATCH (b:Boss)-[:FOUGHT_IN]->(p:Place)
WITH p.name AS place, sum(b.souls_ng) AS souls, count(b) AS bosses
WITH collect({place: place, souls: souls, bosses: bosses}) AS rows
UNWIND rows AS row
WITH row, 1 + size([other IN rows WHERE other.souls > row.souls]) AS rank
WHERE rank <= $top
RETURN row.place AS place, row.souls AS souls, row.bosses AS bosses, rank
ORDER BY rank, place
