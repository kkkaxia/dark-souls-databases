// Import relacji z plików CSV (węzły muszą już istnieć – plik 02_wezly.cypher)
LOAD CSV WITH HEADERS FROM "file:///rel_of_type.csv" AS row
MATCH (i:Item {item_id: row.item_id}), (t:ItemType {name: row.type})
CREATE (i)-[:OF_TYPE]->(t);
LOAD CSV WITH HEADERS FROM "file:///rel_found_in.csv" AS row
MATCH (i:Item {item_id: row.item_id}), (l:Location {loc_id: row.loc_id})
CREATE (i)-[:FOUND_IN]->(l);
// nagrody bossów z warunkiem zdobycia jako właściwością relacji
LOAD CSV WITH HEADERS FROM "file:///rel_drops.csv" AS row
MATCH (b:Boss {boss_id: row.boss_id}), (i:Item {item_id: row.item_id})
CREATE (b)-[:DROPS {condition: CASE row.condition WHEN "" THEN null
                                ELSE row.condition END}]->(i);
LOAD CSV WITH HEADERS FROM "file:///rel_guards.csv" AS row
MATCH (b:Boss {boss_id: row.boss_id}), (l:Location {loc_id: row.loc_id})
CREATE (b)-[:GUARDS]->(l);
// ataki bossa według rodzaju obrażeń: liczba ataków i największe obrażenia
LOAD CSV WITH HEADERS FROM "file:///rel_deals.csv" AS row
MATCH (b:Boss {boss_id: row.boss_id}), (d:DamageType {name: row.damage_type})
CREATE (b)-[:DEALS {attacks: toInteger(row.attacks),
                    max_damage: toInteger(row.max_damage)}]->(d);
