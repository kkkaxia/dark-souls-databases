// D01 (dane) – przedmioty bez lokacji i bez bossa (mają tylko relację OF_TYPE)
MATCH (i:Item)
WHERE COUNT { (i)-[:FOUND_IN]->(:Location) } = 0
  AND COUNT { (i)<-[:DROPS]-(:Boss) } = 0
RETURN count(i) AS przedmioty
