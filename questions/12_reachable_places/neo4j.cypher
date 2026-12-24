MATCH p = SHORTEST 1 (:Place {name: $place})-[:FOUND_IN]-+(other:Place)
WHERE other.name <> $place
RETURN other.name AS place, length(p) / 2 AS hops
ORDER BY hops, place
