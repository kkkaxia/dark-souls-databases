// P12 (W6) – bossowie strzegący lokacji, w których można zdobyć przedmioty upuszczane przez Gaping Dragon
MATCH (g:Boss {name: "Gaping Dragon"})-[:DROPS]->(i:Item)
      -[:FOUND_IN]->(l:Location)<-[:GUARDS]-(b:Boss)
WHERE b <> g
RETURN b.name AS boss, collect(DISTINCT i.name) AS przedmioty,
       collect(DISTINCT l.name) AS lokacje
ORDER BY boss
