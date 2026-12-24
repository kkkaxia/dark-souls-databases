const boss = "Dark Sun Gwyndolin";

db.bosses.aggregate([
  { $match: { name: boss } },
  { $unwind: "$rewards" },
  { $project: { _id: 0, how: "$rewards.how", rewards: "$rewards.items.name" } },
]);
