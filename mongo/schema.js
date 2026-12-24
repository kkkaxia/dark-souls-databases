// Read by `soulsdb load`; it can also be pasted into mongosh.
// One collection per kind of thing. A boss carries everything that belongs only to it.

db.createCollection("items", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "name", "type", "place_ids", "boss_ids"],
      additionalProperties: false,
      properties: {
        _id: { bsonType: "string", pattern: "^item_" },
        name: { bsonType: "string" },
        type: { bsonType: "string" },
        place_ids: { bsonType: "array", uniqueItems: true, items: { bsonType: "string", pattern: "^place_" } },
        boss_ids: { bsonType: "array", uniqueItems: true, items: { bsonType: "string", pattern: "^boss_" } },
      },
    },
  },
});

db.createCollection("places", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "name", "item_ids", "boss_ids"],
      additionalProperties: false,
      properties: {
        _id: { bsonType: "string", pattern: "^place_" },
        name: { bsonType: "string" },
        item_ids: { bsonType: "array", uniqueItems: true, items: { bsonType: "string", pattern: "^item_" } },
        boss_ids: { bsonType: "array", minItems: 1, items: { bsonType: "string", pattern: "^boss_" } },
      },
    },
  },
});

db.createCollection("bosses", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["_id", "name", "optional", "dlc", "place", "souls", "enemies", "attacks", "rewards"],
      additionalProperties: false,
      properties: {
        _id: { bsonType: "string", pattern: "^boss_" },
        name: { bsonType: "string" },
        optional: { bsonType: "bool" },
        dlc: { bsonType: "bool" },
        place: { bsonType: "object", required: ["_id", "name"] },
        souls: { bsonType: "object", required: ["ng", "ng_plus", "ng_plus_2"] },
        enemies: { bsonType: "array", minItems: 1, items: { bsonType: "object", required: ["name"] } },
        attacks: { bsonType: "array", items: { bsonType: "object", required: ["name", "damage_types"] } },
        rewards: { bsonType: "array", items: { bsonType: "object", required: ["how", "items"] } },
      },
    },
  },
});

db.items.createIndex({ name: 1 }, { unique: true });
db.items.createIndex({ place_ids: 1 });
db.items.createIndex({ boss_ids: 1 });
db.places.createIndex({ name: 1 }, { unique: true });
db.bosses.createIndex({ name: 1 }, { unique: true });
db.bosses.createIndex({ "place._id": 1 });

// Every boss, item and place with the ids of its neighbours. $graphLookup follows one field of one collection,
// so the questions about paths need this view.
db.createView("links", "items", [
  { $project: { name: 1, kind: "item", ids: { $concatArrays: ["$place_ids", "$boss_ids"] } } },
  {
    $unionWith: {
      coll: "places",
      pipeline: [{ $project: { name: 1, kind: "place", ids: { $concatArrays: ["$item_ids", "$boss_ids"] } } }],
    },
  },
  {
    $unionWith: {
      coll: "bosses",
      pipeline: [
        {
          $project: {
            name: 1,
            kind: "boss",
            ids: {
              $reduce: {
                input: "$rewards",
                initialValue: ["$place._id"],
                in: { $setUnion: ["$$value", "$$this.items.item_id"] },
              },
            },
          },
        },
      ],
    },
  },
]);
