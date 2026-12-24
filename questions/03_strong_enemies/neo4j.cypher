MATCH (b:Boss)-[:HAS_ENEMY]->(e:Enemy)
WHERE e.hp_ng >= $hp
RETURN b.name AS boss, e.name AS enemy, e.hp_ng AS hp
ORDER BY hp DESC, enemy
