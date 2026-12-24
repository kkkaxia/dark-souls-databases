# 3. Which enemies have at least 5000 hit points in the first playthrough?

Enemies are an array inside the boss in MongoDB, so `$unwind` is needed before each of them can be compared. In Neo4j they are nodes.
One boss can have several enemies, for example the two Bell Gargoyles. The source gives no hit points for the dogs of the Capra Demon,
so they never appear in the answer.

## MongoDB

21 words, [`mongo.js`](mongo.js)

```js
const hp = 5000;

db.bosses.aggregate([
  { $unwind: "$enemies" },
  { $match: { "enemies.hp_ng": { $gte: hp } } },
  { $project: { _id: 0, boss: "$name", enemy: "$enemies.name", hp: "$enemies.hp_ng" } },
  { $sort: { hp: -1, enemy: 1 } },
]);
```

## Neo4j

24 words, [`neo4j.cypher`](neo4j.cypher)

```cypher
MATCH (b:Boss)-[:HAS_ENEMY]->(e:Enemy)
WHERE e.hp_ng >= $hp
RETURN b.name AS boss, e.name AS enemy, e.hp_ng AS hp
ORDER BY hp DESC, enemy
```

## Answer

| boss | enemy | hp |
|---|---|---|
| Four Kings | The Four Kings | 9,504 |
| Manus, Father of the Abyss | Manus, Father of the Abyss | 6,665 |
| Demon Firesage | Demon Firesage | 5,950 |
| Seath the Scaleless | Seath the Scaleless | 5,525 |
| Black Dragon Kalameet | Black Dragon Kalameet | 5,400 |
| Stray Demon | Stray Demon | 5,350 |

Asked with 29 different values, both databases gave the same answers as plain Python.

[All questions](../../README.md#questions)
