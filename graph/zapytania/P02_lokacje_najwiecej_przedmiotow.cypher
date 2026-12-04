// P02 (W1) – pięć lokacji z największą liczbą przedmiotów i liczba bossów w każdej z nich
MATCH (l:Location)<-[:FOUND_IN]-(i:Item)
OPTIONAL MATCH (l)<-[:GUARDS]-(b:Boss)
RETURN l.name AS lokacja, count(DISTINCT i) AS przedmioty,
       count(DISTINCT b) AS bossowie
ORDER BY przedmioty DESC, lokacja
LIMIT 5
