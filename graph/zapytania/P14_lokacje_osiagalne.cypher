// P14 (W6) – lokacje osiągalne z Anor Londo przez wspólne przedmioty (ścieżki o zmiennej długości)
MATCH (a:Location {name: "Anor Londo"})
OPTIONAL MATCH (a)-[:FOUND_IN*2]-(l1:Location)
WHERE l1 <> a
WITH a, count(DISTINCT l1) AS dwie_relacje
OPTIONAL MATCH (a)-[:FOUND_IN*2..4]-(l2:Location)
WHERE l2 <> a
RETURN dwie_relacje, count(DISTINCT l2) AS do_czterech_relacji
