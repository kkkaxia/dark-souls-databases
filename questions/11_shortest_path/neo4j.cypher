MATCH p = ALL SHORTEST (:Boss {name: $start})-[:GIVES|FOUND_IN|FOUGHT_IN]-+(:Boss {name: $end})
UNWIND range(0, length(p)) AS step
WITH DISTINCT step, nodes(p)[step].name AS name ORDER BY name
RETURN step, collect(name) AS names
ORDER BY step
