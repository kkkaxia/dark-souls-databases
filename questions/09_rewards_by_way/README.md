# 9. What does Dark Sun Gwyndolin give, grouped by the way to get it?

The groups are stored in the boss document. In Neo4j they are made again from the property `how` on each relationship.

## MongoDB

13 words, [`mongo.js`](mongo.js)

```js
const boss = "Dark Sun Gwyndolin";

db.bosses.aggregate([
  { $match: { name: boss } },
  { $unwind: "$rewards" },
  { $project: { _id: 0, how: "$rewards.how", rewards: "$rewards.items.name" } },
]);
```

## Neo4j

27 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (:Boss {name: $boss})-[g:GIVES]->(r)
WITH g.how AS how, r.name AS reward ORDER BY how, reward
RETURN how, collect(reward) AS rewards
ORDER BY how
```

## Answer

| how | rewards |
|---|---|
| chest | Brass Armor Set, Sunlight Blade |
| defeat | Soul of Gwyndolin |
| forge | Darkmoon Bow, Tin Darkmoon Catalyst |

Asked with 26 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
