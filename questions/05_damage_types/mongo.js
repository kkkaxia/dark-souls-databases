db.bosses.aggregate([
  { $unwind: "$attacks" },
  { $unwind: "$attacks.damage_types" },
  { $group: { _id: "$attacks.damage_types", attacks: { $sum: 1 }, bosses: { $addToSet: "$_id" } } },
  { $sort: { attacks: -1, _id: 1 } },
  { $project: { _id: 0, damage: "$_id", attacks: 1, bosses: { $size: "$bosses" } } },
]);
