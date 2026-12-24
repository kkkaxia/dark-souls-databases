const item = "Titanite Slab";

db.bosses.aggregate([
  { $unwind: "$rewards" },
  { $match: { "rewards.items.name": item } },
  { $project: { _id: 0, boss: "$name", place: "$place.name", how: "$rewards.how" } },
  { $sort: { boss: 1, how: 1 } },
]);
