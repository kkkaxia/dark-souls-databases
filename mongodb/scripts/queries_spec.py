"""Zrodlo prawdy dla zapytan. Uruchom: py scripts/queries_spec.py  -> queries/queries.json"""
import json
from pathlib import Path

ORN = "boss_dragon_slayer_ornstein_and_executioner_smough"
Q = [
 # ---------------- find (7) ----------------
 dict(id="Q01", kind="find", coll="bosses", req="W4",
      desc="Zwraca bossów z dodatku DLC (Artorias of the Abyss) wraz z lokacją i rodzajem walki.",
      filter={"is_dlc": True}, projection={"name": 1, "location_name": 1, "kind": 1, "_id": 0}),
 dict(id="Q02", kind="find", coll="bosses", req="W3",
      desc="Zwraca opcjonalnych bossów z podstawowej gry (poza DLC), posortowanych alfabetycznie.",
      filter={"is_optional": True, "is_dlc": False},
      projection={"name": 1, "location_name": 1, "_id": 0}, sort={"name": 1}),
 dict(id="Q03", kind="find", coll="items", req="W1",
      desc="Zwraca przedmioty, których opis dostępności wskazuje na lokację Anor Londo (dopasowanie po tablicy location_ids).",
      filter={"location_ids": "loc_anor_londo"}, projection={"name": 1, "type": 1, "_id": 0}, sort={"name": 1}),
 dict(id="Q04", kind="find", coll="bosses", req="W4",
      desc="Zwraca bossów, którzy mają przeciwnika (element tablicy enemies) z HP w NG co najmniej 5000 ($elemMatch).",
      filter={"enemies": {"$elemMatch": {"hp_ng": {"$gte": 5000}}}},
      projection={"name": 1, "enemies.name": 1, "enemies.hp_ng": 1, "_id": 0}, sort={"name": 1}),
 dict(id="Q05", kind="find", coll="items", req="W2",
      desc="Zwraca przedmioty upuszczane przez parę Ornstein i Smough (odwołanie przez tablicę dropped_by).",
      filter={"dropped_by": ORN}, projection={"name": 1, "type": 1, "_id": 0}, sort={"name": 1}),
 dict(id="Q06", kind="find", coll="items", req="W1",
      desc="Zwraca 10 przedmiotów powiązanych z co najmniej trzema lokacjami (istnieje trzeci element tablicy location_ids).",
      filter={"location_ids.2": {"$exists": True}},
      projection={"name": 1, "location_ids": 1, "_id": 0}, sort={"name": 1}, limit=10),
 dict(id="Q07", kind="find", coll="bosses", req="W3",
      desc="Zwraca 5 bossów dających najwięcej dusz w NG+2 (pole zagnieżdżone rewards.souls.ng_plus_2).",
      filter={}, projection={"name": 1, "rewards.souls.ng_plus_2": 1, "_id": 0},
      sort={"rewards.souls.ng_plus_2": -1}, limit=5),
 # ---------------- aggregate (6) ----------------
 dict(id="A01", kind="aggregate", coll="items", req="W6",
      desc="Zwraca liczbę przedmiotów w każdym typie, od najliczniejszego.",
      pipeline=[{"$group": {"_id": "$type", "count": {"$sum": 1}}}, {"$sort": {"count": -1, "_id": 1}}]),
 dict(id="A02", kind="aggregate", coll="bosses", req="W3",
      desc="Zwraca 5 lokacji o największej sumie dusz za pokonanie bossów w NG wraz z liczbą bossów.",
      pipeline=[{"$group": {"_id": "$location_name", "bosses": {"$sum": 1},
                            "total_souls_ng": {"$sum": "$rewards.souls.ng"}}},
                {"$sort": {"total_souls_ng": -1, "_id": 1}}, {"$limit": 5}]),
 dict(id="A03", kind="aggregate", coll="bosses", req="W2",
      desc="Zwraca bossów z największą liczbą nagród będących przedmiotami z kolekcji items (złączenie $lookup po item_id).",
      pipeline=[{"$unwind": "$rewards.drops"}, {"$unwind": "$rewards.drops.items"},
                {"$match": {"rewards.drops.items.item_id": {"$ne": None}}},
                {"$lookup": {"from": "items", "localField": "rewards.drops.items.item_id",
                             "foreignField": "_id", "as": "item"}},
                {"$unwind": "$item"},
                {"$group": {"_id": "$name", "item_names": {"$addToSet": "$item.name"}, "n": {"$sum": 1}}},
                {"$project": {"boss": "$_id", "_id": 0, "n_items": {"$size": "$item_names"}, "item_names": 1}},
                {"$sort": {"n_items": -1, "boss": 1}}, {"$limit": 5}]),
 dict(id="A04", kind="aggregate", coll="bosses", req="W5",
      desc="Zwraca, ilu atakami bossów występuje każdy znormalizowany rodzaj obrażeń (rozwinięcie dwóch tablic: attacks i damage_types_normalized).",
      pipeline=[{"$unwind": "$attacks"}, {"$unwind": "$attacks.damage_types_normalized"},
                {"$group": {"_id": "$attacks.damage_types_normalized", "attacks": {"$sum": 1}}},
                {"$sort": {"attacks": -1, "_id": 1}}]),
 dict(id="A05", kind="aggregate", coll="locations", req="W1",
      desc="Zwraca 5 lokacji z największą liczbą powiązanych przedmiotów oraz liczbą bossów w lokacji.",
      pipeline=[{"$project": {"_id": 0, "name": 1, "n_bosses": {"$size": "$boss_ids"},
                              "n_items": {"$size": "$item_ids"}}},
                {"$sort": {"n_items": -1, "name": 1}}, {"$limit": 5}]),
 dict(id="A06", kind="aggregate", coll="bosses", req="W4",
      desc="Zwraca histogram HP przeciwników w NG (przedziały $bucket) wraz z liczbą przeciwników i ich nazwami.",
      pipeline=[{"$unwind": "$enemies"}, {"$match": {"enemies.hp_ng": {"$ne": None}}},
                {"$bucket": {"groupBy": "$enemies.hp_ng", "boundaries": [0, 1000, 2000, 3000, 5000, 10000],
                             "default": "powyzej", "output": {"count": {"$sum": 1}}}}]),
]
out = Path(__file__).resolve().parent.parent / "queries"
out.mkdir(exist_ok=True)
json.dump(Q, open(out / "queries.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- generator queries.js dla mongosh ----
def js(o): return json.dumps(o, ensure_ascii=False)
lines = ['// Wygenerowano z scripts/queries_spec.py. Uruchom:',
         '//   docker exec mongodb mongosh --quiet /data/queries/queries.js', 'db = db.getSiblingDB("darksouls_db");', ""]
for q in Q:
    lines.append(f'print("\\n=== {q["id"]} ({q["kind"]}, {q["coll"]}) ===");')
    lines.append(f'print({js(q["desc"])});')
    if q["kind"] == "find":
        e = f'db.{q["coll"]}.find({js(q["filter"])}, {js(q["projection"])})'
        if "sort" in q: e += f'.sort({js(q["sort"])})'
        if "limit" in q: e += f'.limit({q["limit"]})'
        lines.append(f'printjson({e}.toArray());')
    else:
        lines.append(f'printjson(db.{q["coll"]}.aggregate({js(q["pipeline"])}).toArray());')
    lines.append("")
(out / "queries.js").write_text("\n".join(lines), encoding="utf-8", newline="\n")
print("OK", len(Q), "zapytan,", sum(q["kind"] == "aggregate" for q in Q), "agregacji")
