const place = "Anor Londo";

db.places.aggregate([
  { $match: { name: place } },
  { $lookup: { from: "items", localField: "_id", foreignField: "place_ids", as: "item" } },
  { $unwind: "$item" },
  { $sort: { "item.name": 1 } },
  { $project: { _id: 0, item: "$item.name", type: "$item.type" } },
]);
