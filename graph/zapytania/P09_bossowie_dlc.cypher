// P09 (W3) – bossowie z dodatku DLC (Artorias of the Abyss) z lokacją, HP i duszami w NG
MATCH (b:Boss {is_dlc: true})-[:GUARDS]->(l:Location)
RETURN b.name AS boss, l.name AS lokacja,
       b.hp_ng_max AS hp, b.souls_ng AS dusze_ng
ORDER BY hp DESC
