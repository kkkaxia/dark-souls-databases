// P01 (W1) – przedmioty, które można zdobyć w lokacji Anor Londo, z typem
MATCH (i:Item)-[:FOUND_IN]->(:Location {name: "Anor Londo"}),
      (i)-[:OF_TYPE]->(t:ItemType)
RETURN i.name AS przedmiot, t.name AS typ
ORDER BY przedmiot
