MATCH (b:Boss)-[:USES]->(a:Attack)-[:DEALS]->(d:DamageType)
RETURN d.name AS damage, count(a) AS attacks, count(DISTINCT b) AS bosses
ORDER BY attacks DESC, damage
