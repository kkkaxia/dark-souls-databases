# 7. Which bosses give a Titanite Slab, and how?

How a reward is obtained is a property of the relationship `GIVES` in Neo4j. In MongoDB it is a field of the group that holds the reward.

43 rewards, mostly weapons and armour, are not in the item list. In Neo4j they have the label `Gear`, so the query names both labels.

## MongoDB

20 words, [`mongo.js`](mongo.js)

```js
const item = "Titanite Slab";

db.bosses.aggregate([
  { $unwind: "$rewards" },
  { $match: { "rewards.items.name": item } },
  { $project: { _id: 0, boss: "$name", place: "$place.name", how: "$rewards.how" } },
  { $sort: { boss: 1, how: 1 } },
]);
```

## Neo4j

26 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (:Item|Gear {name: $item})<-[g:GIVES]-(b:Boss)-[:FOUGHT_IN]->(p:Place)
RETURN b.name AS boss, p.name AS place, g.how AS how
ORDER BY boss, how
```

## Answer

| boss | place | how |
|---|---|---|
| Black Dragon Kalameet | Royal Wood | chest |
| Stray Demon | Northern Undead Asylum (Revisited) | defeat |

Asked with 180 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
