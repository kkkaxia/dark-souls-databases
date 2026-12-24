const top = 5;

db.places.aggregate([
  { $project: { _id: 0, place: "$name", items: { $size: "$item_ids" }, bosses: { $size: "$boss_ids" } } },
  { $setWindowFields: { sortBy: { items: -1 }, output: { rank: { $rank: {} } } } },
  { $match: { rank: { $lte: top } } },
  { $sort: { rank: 1, place: 1 } },
]);
