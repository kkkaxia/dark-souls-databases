# 5. Which kinds of damage do boss attacks deal?

An attack can deal two kinds of damage and then counts for both. In MongoDB that takes two `$unwind` stages, in Neo4j one longer pattern.
The source calls five attacks of the Asylum Demon "Normal". They are physical damage and are counted as such.

## MongoDB

29 words, [`mongo.js`](mongo.js)

```js
db.bosses.aggregate([
  { $unwind: "$attacks" },
  { $unwind: "$attacks.damage_types" },
  { $group: { _id: "$attacks.damage_types", attacks: { $sum: 1 }, bosses: { $addToSet: "$_id" } } },
  { $sort: { attacks: -1, _id: 1 } },
  { $project: { _id: 0, damage: "$_id", attacks: 1, bosses: { $size: "$bosses" } } },
]);
```

## Neo4j

27 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (b:Boss)-[:USES]->(a:Attack)-[:DEALS]->(d:DamageType)
RETURN d.name AS damage, count(a) AS attacks, count(DISTINCT b) AS bosses
ORDER BY attacks DESC, damage
```

## Answer

| damage | attacks | bosses |
|---|---|---|
| physical | 60 | 23 |
| magic | 20 | 10 |
| fire | 16 | 6 |
| lightning | 4 | 2 |
| toxic | 3 | 1 |
| bleed | 2 | 1 |
| curse | 2 | 1 |
| dark | 2 | 1 |
| acid / durability | 1 | 1 |
| knockdown | 1 | 1 |
| poison | 1 | 1 |
| stamina / stagger | 1 | 1 |

Both databases gave the same answer as plain Python.

[All questions](../../README.md#questions)
