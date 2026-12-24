# 6. How many items are there of each type?

The simplest grouping there is. The two queries have the same length and nearly the same structure.

## MongoDB

19 words, [`mongo.js`](mongo.js)

```js
db.items.aggregate([
  { $group: { _id: "$type", items: { $sum: 1 } } },
  { $sort: { items: -1, _id: 1 } },
  { $project: { _id: 0, type: "$_id", items: 1 } },
]);
```

## Neo4j

19 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (i:Item)-[:OF_TYPE]->(t:ItemType)
RETURN t.name AS type, count(i) AS items
ORDER BY items DESC, type
```

## Answer

| type | items |
|---|---|
| Key | 25 |
| Soul | 21 |
| Consumable | 20 |
| Multiplayer Item | 15 |
| Upgrade Material | 14 |
| Miscellaneous | 13 |
| Ember | 9 |
| Key Bonfire Item | 8 |
| Projectile | 7 |
| Carving | 5 |

Both databases gave the same answer as plain Python.

[All questions](../../README.md#questions)
