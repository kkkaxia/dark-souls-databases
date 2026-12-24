# 1. Which items can be found in Anor Londo?

In MongoDB the link is stored twice, as `place_ids` in the item and `item_ids` in the place. `$lookup` uses the index on
`items.place_ids`. In Neo4j the link is one relationship, `FOUND_IN`, and the type of the item is a node of its own.

## MongoDB

25 words, [`mongo.js`](mongo.js)

```js
const place = "Anor Londo";

db.places.aggregate([
  { $match: { name: place } },
  { $lookup: { from: "items", localField: "_id", foreignField: "place_ids", as: "item" } },
  { $unwind: "$item" },
  { $sort: { "item.name": 1 } },
  { $project: { _id: 0, item: "$item.name", type: "$item.type" } },
]);
```

## Neo4j

20 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (:Place {name: $place})<-[:FOUND_IN]-(i:Item)-[:OF_TYPE]->(t:ItemType)
RETURN i.name AS item, t.name AS type
ORDER BY item
```

## Answer

| item | type |
|---|---|
| Demon Titanite | Upgrade Material |
| Divine Blessing | Consumable |
| Fire Keeper Soul | Consumable |
| Gold Coin | Miscellaneous |
| Large Titanite Shard | Upgrade Material |
| Silver Coin | Miscellaneous |
| Soul of a Hero | Soul |
| Souvenir of Reprisal | Multiplayer Item |
| Sunlight Medal | Multiplayer Item |
| Throwing Knife | Projectile |
| Titanite Chunk | Upgrade Material |
| Twinkling Titanite | Upgrade Material |

Asked with 22 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
