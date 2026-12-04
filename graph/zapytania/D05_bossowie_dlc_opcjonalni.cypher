// D05 (kontrola P06) – bossowie z dodatku DLC i informacja, czy są opcjonalni
MATCH (b:Boss {is_dlc: true})
RETURN b.name AS boss, b.is_optional AS opcjonalny
ORDER BY boss
