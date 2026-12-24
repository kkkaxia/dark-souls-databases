const boss = "Gaping Dragon";

db.bosses.aggregate([
  { $match: { name: boss } },
  { $lookup: { from: "items", localField: "_id", foreignField: "boss_ids", as: "item" } },
  { $unwind: "$item" },
  { $lookup: { from: "bosses", localField: "item.place_ids", foreignField: "place._id", as: "other" } },
  { $unwind: "$other" },
  { $match: { "other.name": { $ne: boss } } },
  { $sort: { "item.name": 1 } },
  { $group: { _id: { boss: "$other.name", place: "$other.place.name" }, items: { $push: "$item.name" } } },
  { $sort: { "_id.boss": 1 } },
  { $project: { _id: 0, boss: "$_id.boss", place: "$_id.place", items: 1 } },
]);
