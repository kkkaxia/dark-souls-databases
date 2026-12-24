# 2. Which five places have the most items?

A plain `LIMIT 5` can cut a tie in half. Here equal places share a rank, and every place with a rank up to 5 is returned.
MongoDB has `$rank` in `$setWindowFields`. Cypher has no window functions, so the rank is the number of places with more items, plus one.

## MongoDB

28 words, [`mongo.js`](mongo.js)

```js
const top = 5;

db.places.aggregate([
  { $project: { _id: 0, place: "$name", items: { $size: "$item_ids" }, bosses: { $size: "$boss_ids" } } },
  { $setWindowFields: { sortBy: { items: -1 }, output: { rank: { $rank: {} } } } },
  { $match: { rank: { $lte: top } } },
  { $sort: { rank: 1, place: 1 } },
]);
```

## Neo4j

61 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (p:Place)
WITH p.name AS place, COUNT { (p)<-[:FOUND_IN]-() } AS items, COUNT { (p)<-[:FOUGHT_IN]-() } AS bosses
WITH collect({place: place, items: items, bosses: bosses}) AS rows
UNWIND rows AS row
WITH row, 1 + size([other IN rows WHERE other.items > row.items]) AS rank
WHERE rank <= $top
RETURN row.place AS place, row.items AS items, row.bosses AS bosses, rank
ORDER BY rank, place
```

## Answer

| place | items | bosses | rank |
|---|---|---|---|
| The Duke's Archives & Crystal Cave | 19 | 1 | 1 |
| Darkroot Garden | 16 | 2 | 2 |
| Undead Burg | 16 | 1 | 2 |
| Anor Londo | 12 | 2 | 4 |
| Undead Parish | 12 | 1 | 4 |

Asked with 22 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
