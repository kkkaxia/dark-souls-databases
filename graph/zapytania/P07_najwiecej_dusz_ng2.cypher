// P07 (W3) – pięciu bossów dających najwięcej dusz w NG+2, z HP i informacją o DLC
MATCH (b:Boss)
RETURN b.name AS boss, b.souls_ng_plus_2 AS dusze_ng2,
       b.hp_ng_max AS hp, b.is_dlc AS dlc
ORDER BY dusze_ng2 DESC, boss
LIMIT 5
