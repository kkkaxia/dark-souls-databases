// P10 (W4) – liczba ataków bossów według rodzaju obrażeń
MATCH (:Boss)-[r:DEALS]->(d:DamageType)
RETURN d.name AS rodzaj, sum(r.attacks) AS ataki,
       count(r) AS bossowie
ORDER BY ataki DESC, rodzaj
