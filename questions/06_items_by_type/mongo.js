db.items.aggregate([
  { $group: { _id: "$type", items: { $sum: 1 } } },
  { $sort: { items: -1, _id: 1 } },
  { $project: { _id: 0, type: "$_id", items: 1 } },
]);
