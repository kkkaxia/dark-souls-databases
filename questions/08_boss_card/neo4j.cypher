MATCH (b:Boss {name: $boss})-[:FOUGHT_IN]->(p:Place)
RETURN b.name AS name, b.optional AS optional, b.dlc AS dlc,
       {name: p.name} AS place,
       {ng: b.souls_ng, ng_plus: b.souls_ng_plus, ng_plus_2: b.souls_ng_plus_2} AS souls,
       COLLECT {
         MATCH (b)-[:HAS_ENEMY]->(e:Enemy)
         RETURN e {.name, .hp_ng, .hp_ng_plus} ORDER BY e.name
       } AS enemies,
       COLLECT {
         MATCH (b)-[:USES]->(a:Attack)
         RETURN a {.name, .damage, damage_types: COLLECT {
           MATCH (a)-[:DEALS]->(d:DamageType) RETURN d.name ORDER BY d.name
         }} ORDER BY a.name
       } AS attacks,
       COLLECT {
         MATCH (b)-[g:GIVES]->(r)
         WITH g.how AS how, r.name AS reward ORDER BY how, reward
         WITH how, collect({name: reward}) AS items ORDER BY how
         RETURN {how: how, items: items}
       } AS rewards
