# 11. How are Crossbreed Priscilla and Gwyn connected?

This is the longest of the shortest paths between any two bosses: six steps. The answer contains all shortest paths at once, grouped by the distance
from the start.

Cypher has `ALL SHORTEST`. MongoDB has `$graphLookup`, which returns distances but no paths. The query therefore searches from both
ends: a node is on a shortest path when its two distances add up to the smallest sum. `$graphLookup` follows a single field of a single collection,
so it needs the view `links` from [`mongo/schema.js`](../../mongo/schema.js), which is not counted in the length of the query (44 words).

## MongoDB

94 words, [`mongo.js`](mongo.js)

```js
const start = "Crossbreed Priscilla";
const end = "Gwyn, Lord of Cinder";

db.links.aggregate([
  { $match: { kind: "boss", name: start } },
  { $lookup: { from: "bosses", pipeline: [{ $match: { name: end } }], as: "end" } },
  {
    $graphLookup: {
      from: "links",
      startWith: "$_id",
      connectFromField: "ids",
      connectToField: "_id",
      as: "ahead",
      depthField: "step",
    },
  },
  {
    $graphLookup: {
      from: "links",
      startWith: "$end._id",
      connectFromField: "ids",
      connectToField: "_id",
      as: "back",
      depthField: "left",
    },
  },
  { $project: { node: { $concatArrays: ["$ahead", "$back"] } } },
  { $unwind: "$node" },
  { $group: { _id: "$node.name", step: { $max: "$node.step" }, left: { $max: "$node.left" } } },
  { $sort: { _id: 1 } },
  { $group: { _id: { $add: ["$step", "$left"] }, on_the_way: { $push: { name: "$_id", step: "$step" } } } },
  { $sort: { _id: 1 } },
  { $limit: 1 },
  { $unwind: "$on_the_way" },
  { $group: { _id: "$on_the_way.step", names: { $push: "$on_the_way.name" } } },
  { $sort: { _id: 1 } },
  { $project: { _id: 0, step: "$_id", names: 1 } },
]);
```

## Neo4j

41 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH p = ALL SHORTEST (:Boss {name: $start})-[:GIVES|FOUND_IN|FOUGHT_IN]-+(:Boss {name: $end})
UNWIND range(0, length(p)) AS step
WITH DISTINCT step, nodes(p)[step].name AS name ORDER BY name
RETURN step, collect(name) AS names
ORDER BY step
```

## Answer

| step | names |
|---|---|
| 0 | Crossbreed Priscilla |
| 1 | Painted World of Ariamis |
| 2 | Dried Finger, Egg Vermifuge, Gold Coin, Humanity, Large Titanite Shard |
| 3 | Anor Londo, Chasm of the Abyss, Darkroot Garden, Oolacile Township Colosseum, Royal Wood, Sen's Fortress, The Duke's Archives & Crystal Cave, Tomb of the Giants, Undead Burg, Undead Parish |
| 4 | Blue Titanite Chunk, Titanite Chunk, White Titanite Chunk |
| 5 | Kiln of the First Flame |
| 6 | Gwyn, Lord of Cinder |

Asked for all 325 pairs of bosses in both directions, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
