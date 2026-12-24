# 8. Everything about one boss: Bell Gargoyles

The document in MongoDB already is the answer, so the query only names it and hides the ids. In Neo4j the same facts are spread over
nodes for the place, enemies, attacks, damage types and rewards, and the query has to put the nested lists together again.

## MongoDB

9 words, [`mongo.js`](mongo.js)

```js
const boss = "Bell Gargoyles";

db.bosses.find({ name: boss }, { _id: 0, "place._id": 0, "rewards.items.item_id": 0 });
```

## Neo4j

107 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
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
```

## Answer

```json
{
  "name": "Bell Gargoyles",
  "optional": false,
  "dlc": false,
  "place": {
    "name": "Undead Parish"
  },
  "souls": {
    "ng": 10000,
    "ng_plus": 50000,
    "ng_plus_2": 50000
  },
  "enemies": [
    {
      "name": "First Bell Gargoyle",
      "hp_ng": 999,
      "hp_ng_plus": 2499
    },
    {
      "name": "Second Bell Gargoyle",
      "hp_ng": 480,
      "hp_ng_plus": 1200
    }
  ],
  "attacks": [
    {
      "name": "Fire Breath (Flying)",
      "damage_types": [
        "fire"
      ]
    },
    {
      "name": "Fire Breath (Grounded)",
      "damage_types": [
        "fire"
      ]
    },
    {
      "name": "Halberd Slam",
      "damage_types": [
        "physical"
      ]
    },
    {
      "name": "Halberd Sweep",
      "damage_types": [
        "physical"
      ]
    },
    {
      "name": "Jumping Attack",
      "damage_types": [
        "physical"
      ]
    },
    {
      "name": "Tail Whip",
      "damage_types": [
        "physical"
      ]
    }
  ],
  "rewards": [
    {
      "how": "chance",
      "items": [
        {
          "name": "Gargoyle Halberd"
        },
        {
          "name": "Gargoyle Helm"
        },
        {
          "name": "Gargoyle's Shield"
        }
      ]
    },
    {
      "how": "defeat",
      "items": [
        {
          "name": "Twin Humanities"
        }
      ]
    },
    {
      "how": "tail",
      "items": [
        {
          "name": "Gargoyle Tail Axe"
        }
      ]
    }
  ]
}
```

Asked with 26 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
