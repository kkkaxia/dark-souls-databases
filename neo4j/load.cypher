// Parameters: $places, $items and $bosses, the same documents that go to MongoDB.

UNWIND $places AS row
CREATE (:Place {id: row._id, name: row.name});

UNWIND $items AS row
CREATE (i:Item {id: row._id, name: row.name})
MERGE (t:ItemType {name: row.type})
CREATE (i)-[:OF_TYPE]->(t)
WITH i, row
MATCH (p:Place) WHERE p.id IN row.place_ids
CREATE (i)-[:FOUND_IN]->(p);

UNWIND $bosses AS row
MATCH (p:Place {id: row.place._id})
CREATE (b:Boss {id: row._id, name: row.name, optional: row.optional, dlc: row.dlc,
                souls_ng: row.souls.ng, souls_ng_plus: row.souls.ng_plus, souls_ng_plus_2: row.souls.ng_plus_2})
CREATE (b)-[:FOUGHT_IN]->(p);

UNWIND $bosses AS row
MATCH (b:Boss {id: row._id})
UNWIND row.enemies AS enemy
CREATE (b)-[:HAS_ENEMY]->(:Enemy {name: enemy.name, hp_ng: enemy.hp_ng, hp_ng_plus: enemy.hp_ng_plus});

UNWIND $bosses AS row
MATCH (b:Boss {id: row._id})
UNWIND row.attacks AS attack
CREATE (b)-[:USES]->(a:Attack {name: attack.name, damage: attack.damage})
WITH a, attack
UNWIND attack.damage_types AS type
MERGE (d:DamageType {name: type})
CREATE (a)-[:DEALS]->(d);

// A reward from the item list is an Item, any other reward (weapons, armour, rings) is Gear.
UNWIND $bosses AS row
MATCH (b:Boss {id: row._id})
UNWIND row.rewards AS way
UNWIND way.items AS reward
CALL (b, way, reward) {
  WITH * WHERE reward.item_id IS NOT NULL
  MATCH (i:Item {id: reward.item_id})
  CREATE (b)-[:GIVES {how: way.how}]->(i)
  UNION
  WITH * WHERE reward.item_id IS NULL
  MERGE (g:Gear {name: reward.name})
  CREATE (b)-[:GIVES {how: way.how}]->(g)
};
