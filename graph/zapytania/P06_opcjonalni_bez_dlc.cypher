// P06 (W3) – opcjonalni bossowie z podstawowej wersji gry (bez DLC) z lokacją walki
MATCH (b:Boss {is_optional: true, is_dlc: false})-[:GUARDS]->(l:Location)
RETURN b.name AS boss, l.name AS lokacja
ORDER BY boss
