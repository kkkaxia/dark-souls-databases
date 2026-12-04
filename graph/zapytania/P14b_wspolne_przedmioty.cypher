// P14 (W6) – lokacje z największą liczbą przedmiotów wspólnych z Anor Londo
MATCH (:Location {name: "Anor Londo"})<-[:FOUND_IN]-(i:Item)
      -[:FOUND_IN]->(l:Location)
RETURN l.name AS lokacja, count(i) AS wspolne,
       collect(i.name) AS przedmioty
ORDER BY wspolne DESC, lokacja
LIMIT 5
