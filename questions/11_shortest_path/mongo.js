const start = "Crossbreed Priscilla";
const end = "Gwyn, Lord of Cinder";

db.links.aggregate([
  { $match: { kind: "boss", name: start } },
  { $lookup: { from: "bosses", pipeline: [{ $match: { name: end } }], as: "end" } },
  {
    $graphLookup: {
      from: "links",
      startWith: "$_id",
      connectFromField: "ids",
      connectToField: "_id",
      as: "ahead",
      depthField: "step",
    },
  },
  {
    $graphLookup: {
      from: "links",
      startWith: "$end._id",
      connectFromField: "ids",
      connectToField: "_id",
      as: "back",
      depthField: "left",
    },
  },
  { $project: { node: { $concatArrays: ["$ahead", "$back"] } } },
  { $unwind: "$node" },
  { $group: { _id: "$node.name", step: { $max: "$node.step" }, left: { $max: "$node.left" } } },
  { $sort: { _id: 1 } },
  { $group: { _id: { $add: ["$step", "$left"] }, on_the_way: { $push: { name: "$_id", step: "$step" } } } },
  { $sort: { _id: 1 } },
  { $limit: 1 },
  { $unwind: "$on_the_way" },
  { $group: { _id: "$on_the_way.step", names: { $push: "$on_the_way.name" } } },
  { $sort: { _id: 1 } },
  { $project: { _id: 0, step: "$_id", names: 1 } },
]);
