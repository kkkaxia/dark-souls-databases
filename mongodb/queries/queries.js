// Wygenerowano z scripts/queries_spec.py. Uruchom:
//   docker exec mongodb mongosh --quiet /data/queries/queries.js
db = db.getSiblingDB("darksouls_db");

print("\n=== Q01 (find, bosses) ===");
print("Zwraca bossów z dodatku DLC (Artorias of the Abyss) wraz z lokacją i rodzajem walki.");
printjson(db.bosses.find({"is_dlc": true}, {"name": 1, "location_name": 1, "kind": 1, "_id": 0}).toArray());

print("\n=== Q02 (find, bosses) ===");
print("Zwraca opcjonalnych bossów z podstawowej gry (poza DLC), posortowanych alfabetycznie.");
printjson(db.bosses.find({"is_optional": true, "is_dlc": false}, {"name": 1, "location_name": 1, "_id": 0}).sort({"name": 1}).toArray());

print("\n=== Q03 (find, items) ===");
print("Zwraca przedmioty, których opis dostępności wskazuje na lokację Anor Londo (dopasowanie po tablicy location_ids).");
printjson(db.items.find({"location_ids": "loc_anor_londo"}, {"name": 1, "type": 1, "_id": 0}).sort({"name": 1}).toArray());

print("\n=== Q04 (find, bosses) ===");
print("Zwraca bossów, którzy mają przeciwnika (element tablicy enemies) z HP w NG co najmniej 5000 ($elemMatch).");
printjson(db.bosses.find({"enemies": {"$elemMatch": {"hp_ng": {"$gte": 5000}}}}, {"name": 1, "enemies.name": 1, "enemies.hp_ng": 1, "_id": 0}).sort({"name": 1}).toArray());

print("\n=== Q05 (find, items) ===");
print("Zwraca przedmioty upuszczane przez parę Ornstein i Smough (odwołanie przez tablicę dropped_by).");
printjson(db.items.find({"dropped_by": "boss_dragon_slayer_ornstein_and_executioner_smough"}, {"name": 1, "type": 1, "_id": 0}).sort({"name": 1}).toArray());

print("\n=== Q06 (find, items) ===");
print("Zwraca 10 przedmiotów powiązanych z co najmniej trzema lokacjami (istnieje trzeci element tablicy location_ids).");
printjson(db.items.find({"location_ids.2": {"$exists": true}}, {"name": 1, "location_ids": 1, "_id": 0}).sort({"name": 1}).limit(10).toArray());

print("\n=== Q07 (find, bosses) ===");
print("Zwraca 5 bossów dających najwięcej dusz w NG+2 (pole zagnieżdżone rewards.souls.ng_plus_2).");
printjson(db.bosses.find({}, {"name": 1, "rewards.souls.ng_plus_2": 1, "_id": 0}).sort({"rewards.souls.ng_plus_2": -1}).limit(5).toArray());

print("\n=== A01 (aggregate, items) ===");
print("Zwraca liczbę przedmiotów w każdym typie, od najliczniejszego.");
printjson(db.items.aggregate([{"$group": {"_id": "$type", "count": {"$sum": 1}}}, {"$sort": {"count": -1, "_id": 1}}]).toArray());

print("\n=== A02 (aggregate, bosses) ===");
print("Zwraca 5 lokacji o największej sumie dusz za pokonanie bossów w NG wraz z liczbą bossów.");
printjson(db.bosses.aggregate([{"$group": {"_id": "$location_name", "bosses": {"$sum": 1}, "total_souls_ng": {"$sum": "$rewards.souls.ng"}}}, {"$sort": {"total_souls_ng": -1, "_id": 1}}, {"$limit": 5}]).toArray());

print("\n=== A03 (aggregate, bosses) ===");
print("Zwraca bossów z największą liczbą nagród będących przedmiotami z kolekcji items (złączenie $lookup po item_id).");
printjson(db.bosses.aggregate([{"$unwind": "$rewards.drops"}, {"$unwind": "$rewards.drops.items"}, {"$match": {"rewards.drops.items.item_id": {"$ne": null}}}, {"$lookup": {"from": "items", "localField": "rewards.drops.items.item_id", "foreignField": "_id", "as": "item"}}, {"$unwind": "$item"}, {"$group": {"_id": "$name", "item_names": {"$addToSet": "$item.name"}, "n": {"$sum": 1}}}, {"$project": {"boss": "$_id", "_id": 0, "n_items": {"$size": "$item_names"}, "item_names": 1}}, {"$sort": {"n_items": -1, "boss": 1}}, {"$limit": 5}]).toArray());

print("\n=== A04 (aggregate, bosses) ===");
print("Zwraca, ilu atakami bossów występuje każdy znormalizowany rodzaj obrażeń (rozwinięcie dwóch tablic: attacks i damage_types_normalized).");
printjson(db.bosses.aggregate([{"$unwind": "$attacks"}, {"$unwind": "$attacks.damage_types_normalized"}, {"$group": {"_id": "$attacks.damage_types_normalized", "attacks": {"$sum": 1}}}, {"$sort": {"attacks": -1, "_id": 1}}]).toArray());

print("\n=== A05 (aggregate, locations) ===");
print("Zwraca 5 lokacji z największą liczbą powiązanych przedmiotów oraz liczbą bossów w lokacji.");
printjson(db.locations.aggregate([{"$project": {"_id": 0, "name": 1, "n_bosses": {"$size": "$boss_ids"}, "n_items": {"$size": "$item_ids"}}}, {"$sort": {"n_items": -1, "name": 1}}, {"$limit": 5}]).toArray());

print("\n=== A06 (aggregate, bosses) ===");
print("Zwraca histogram HP przeciwników w NG (przedziały $bucket) wraz z liczbą przeciwników i ich nazwami.");
printjson(db.bosses.aggregate([{"$unwind": "$enemies"}, {"$match": {"enemies.hp_ng": {"$ne": null}}}, {"$bucket": {"groupBy": "$enemies.hp_ng", "boundaries": [0, 1000, 2000, 3000, 5000, 10000], "default": "powyzej", "output": {"count": {"$sum": 1}}}}]).toArray());
