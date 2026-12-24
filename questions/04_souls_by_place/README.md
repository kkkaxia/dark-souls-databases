# 4. Where do bosses give the most souls in total?

Six places share rank 4 with 60,000 souls each. A query with `LIMIT 5` shows two of them and gives no sign that four are missing.
Both queries rank the places instead, as in [question 2](../02_places_with_most_items/README.md).

## MongoDB

37 words, [`mongo.js`](mongo.js)

```js
const top = 5;

db.bosses.aggregate([
  { $group: { _id: "$place.name", souls: { $sum: "$souls.ng" }, bosses: { $sum: 1 } } },
  { $setWindowFields: { sortBy: { souls: -1 }, output: { rank: { $rank: {} } } } },
  { $match: { rank: { $lte: top } } },
  { $sort: { rank: 1, _id: 1 } },
  { $project: { _id: 0, place: "$_id", souls: 1, bosses: 1, rank: 1 } },
]);
```

## Neo4j

62 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (b:Boss)-[:FOUGHT_IN]->(p:Place)
WITH p.name AS place, sum(b.souls_ng) AS souls, count(b) AS bosses
WITH collect({place: place, souls: souls, bosses: bosses}) AS rows
UNWIND rows AS row
WITH row, 1 + size([other IN rows WHERE other.souls > row.souls]) AS rank
WHERE rank <= $top
RETURN row.place AS place, row.souls AS souls, row.bosses AS bosses, rank
ORDER BY rank, place
```

## Answer

| place | souls | bosses | rank |
|---|---|---|---|
| Anor Londo | 90,000 | 2 | 1 |
| Demon Ruins | 80,000 | 3 | 2 |
| Kiln of the First Flame | 70,000 | 1 | 3 |
| Chasm of the Abyss | 60,000 | 1 | 4 |
| Lost Izalith | 60,000 | 1 | 4 |
| Royal Wood | 60,000 | 1 | 4 |
| The Abyss | 60,000 | 1 | 4 |
| The Duke's Archives & Crystal Cave | 60,000 | 1 | 4 |
| Tomb of the Giants | 60,000 | 1 | 4 |

Asked with 22 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
