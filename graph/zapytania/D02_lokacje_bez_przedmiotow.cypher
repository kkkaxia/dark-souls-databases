// D02 (dane) – lokacje, w których nie ma żadnego przedmiotu
MATCH (l:Location)
WHERE NOT EXISTS { (:Item)-[:FOUND_IN]->(l) }
RETURN l.name AS lokacja
ORDER BY lokacja
