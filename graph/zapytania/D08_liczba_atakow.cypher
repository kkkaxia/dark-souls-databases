// D08 (kontrola P10) – liczba ataków bossów (właściwość attacks) i suma ataków według rodzaju obrażeń (relacje DEALS)
MATCH (b:Boss)
WITH sum(b.attacks) AS ataki_bossow
MATCH (:Boss)-[r:DEALS]->(:DamageType)
RETURN ataki_bossow, sum(r.attacks) AS ataki_wg_rodzaju
