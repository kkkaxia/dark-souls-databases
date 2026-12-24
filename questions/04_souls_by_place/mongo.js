const top = 5;

db.bosses.aggregate([
  { $group: { _id: "$place.name", souls: { $sum: "$souls.ng" }, bosses: { $sum: 1 } } },
  { $setWindowFields: { sortBy: { souls: -1 }, output: { rank: { $rank: {} } } } },
  { $match: { rank: { $lte: top } } },
  { $sort: { rank: 1, _id: 1 } },
  { $project: { _id: 0, place: "$_id", souls: 1, bosses: 1, rank: 1 } },
]);
