const place = "Quelaag's Domain";

db.links.aggregate([
  { $match: { kind: "place", name: place } },
  {
    $graphLookup: {
      from: "links",
      startWith: "$ids",
      connectFromField: "ids",
      connectToField: "_id",
      as: "node",
      depthField: "depth",
      restrictSearchWithMatch: { kind: { $ne: "boss" } },
    },
  },
  { $unwind: "$node" },
  { $match: { "node.kind": "place", "node.name": { $ne: place } } },
  { $project: { _id: 0, place: "$node.name", hops: { $divide: [{ $add: ["$node.depth", 1] }, 2] } } },
  { $sort: { hops: 1, place: 1 } },
]);
