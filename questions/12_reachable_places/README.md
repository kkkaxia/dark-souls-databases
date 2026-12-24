# 12. Which places can be reached from Quelaag's Domain through shared items?

One hop leads from a place to another place where the same item can be found. Only one item can be found in Quelaag's Domain, the Egg Vermifuge,
and still 19 of the other 21 places are at most three hops away. The Abyss and Sanctuary Garden have no items, so nothing leads there.

A hop is two relationships, so both queries divide the distance by two. In MongoDB the view `links` is used again, without bosses. As in
[question 11](../11_shortest_path/README.md), the view (44 words) is not counted in the length of the query.

## MongoDB

47 words, [`mongo.js`](mongo.js)

```js
const place = "Quelaag's Domain";

db.links.aggregate([
  { $match: { kind: "place", name: place } },
  {
    $graphLookup: {
      from: "links",
      startWith: "$ids",
      connectFromField: "ids",
      connectToField: "_id",
      as: "node",
      depthField: "depth",
      restrictSearchWithMatch: { kind: { $ne: "boss" } },
    },
  },
  { $unwind: "$node" },
  { $match: { "node.kind": "place", "node.name": { $ne: place } } },
  { $project: { _id: 0, place: "$node.name", hops: { $divide: [{ $add: ["$node.depth", 1] }, 2] } } },
  { $sort: { hops: 1, place: 1 } },
]);
```

## Neo4j

26 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH p = SHORTEST 1 (:Place {name: $place})-[:FOUND_IN]-+(other:Place)
WHERE other.name <> $place
RETURN other.name AS place, length(p) / 2 AS hops
ORDER BY hops, place
```

## Answer

| place | hops |
|---|---|
| Darkroot Garden | 1 |
| Demon Ruins | 1 |
| Painted World of Ariamis | 1 |
| Anor Londo | 2 |
| Chasm of the Abyss | 2 |
| Kiln of the First Flame | 2 |
| Lost Izalith | 2 |
| Lower Undead Burg | 2 |
| Oolacile Township Colosseum | 2 |
| Royal Wood | 2 |
| Sen's Fortress | 2 |
| The Catacombs | 2 |
| The Depths | 2 |
| The Duke's Archives & Crystal Cave | 2 |
| Tomb of the Giants | 2 |
| Undead Burg | 2 |
| Undead Parish | 2 |
| Northern Undead Asylum | 3 |
| Northern Undead Asylum (Revisited) | 3 |

Asked with 22 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
