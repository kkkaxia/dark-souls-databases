const boss = "Bell Gargoyles";

db.bosses.find({ name: boss }, { _id: 0, "place._id": 0, "rewards.items.item_id": 0 });
