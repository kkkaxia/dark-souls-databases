const hp = 5000;

db.bosses.aggregate([
  { $unwind: "$enemies" },
  { $match: { "enemies.hp_ng": { $gte: hp } } },
  { $project: { _id: 0, boss: "$name", enemy: "$enemies.name", hp: "$enemies.hp_ng" } },
  { $sort: { hp: -1, enemy: 1 } },
]);
