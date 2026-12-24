# 10. Where else can the rewards of the Gaping Dragon be found, and which bosses are there?

The path goes from the boss to its rewards, from there to places and to the bosses in these places: three relationships. In Cypher it is one
line. In MongoDB each step is a join and the result has to be grouped again.

The coursework gave nine bosses here. The Asylum Demon was one of them because of a mistake in the source data, see
[data/README.md](../../data/README.md).

## MongoDB

54 words, [`mongo.js`](mongo.js)

```js
const boss = "Gaping Dragon";

db.bosses.aggregate([
  { $match: { name: boss } },
  { $lookup: { from: "items", localField: "_id", foreignField: "boss_ids", as: "item" } },
  { $unwind: "$item" },
  { $lookup: { from: "bosses", localField: "item.place_ids", foreignField: "place._id", as: "other" } },
  { $unwind: "$other" },
  { $match: { "other.name": { $ne: boss } } },
  { $sort: { "item.name": 1 } },
  { $group: { _id: { boss: "$other.name", place: "$other.place.name" }, items: { $push: "$item.name" } } },
  { $sort: { "_id.boss": 1 } },
  { $project: { _id: 0, boss: "$_id.boss", place: "$_id.place", items: 1 } },
]);
```

## Neo4j

38 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (:Boss {name: $boss})-[:GIVES]->(i:Item)-[:FOUND_IN]->(p:Place)<-[:FOUGHT_IN]-(other:Boss)
WHERE other.name <> $boss
WITH DISTINCT other, p, i ORDER BY i.name
RETURN other.name AS boss, p.name AS place, collect(i.name) AS items
ORDER BY boss
```

## Answer

| boss | place | items |
|---|---|---|
| Bed of Chaos | Lost Izalith | Twin Humanities |
| Capra Demon | Lower Undead Burg | Twin Humanities |
| Ceaseless Discharge | Demon Ruins | Homeward Bone |
| Centipede Demon | Demon Ruins | Homeward Bone |
| Demon Firesage | Demon Ruins | Homeward Bone |
| Great Grey Wolf Sif | Darkroot Garden | Twin Humanities |
| Manus, Father of the Abyss | Chasm of the Abyss | Twin Humanities |
| Moonlight Butterfly | Darkroot Garden | Twin Humanities |

Asked with 26 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
