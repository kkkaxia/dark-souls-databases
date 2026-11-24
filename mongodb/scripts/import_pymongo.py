#!/usr/bin/env python3
"""Import data/*.json (JSON Lines) do bazy darksouls_db przez PyMongo + indeksy.
Uruchom: py scripts/import_pymongo.py [--uri mongodb://localhost:27017]"""
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--uri", default="mongodb://localhost:27017")
ap.add_argument("--mock", action="store_true", help="tylko do testow (mongomock)")
a = ap.parse_args()

if a.mock:
    import mongomock; client = mongomock.MongoClient()
else:
    from pymongo import MongoClient; client = MongoClient(a.uri)
db = client["darksouls_db"]
for name in ("items", "bosses", "locations"):
    docs = [json.loads(l) for l in open(ROOT / "data" / f"{name}.json", encoding="utf-8") if l.strip()]
    db.drop_collection(name)
    db[name].insert_many(docs)
    print(f"{name}: {db[name].count_documents({})} dokumentow")
db.items.create_index("type"); db.items.create_index("location_ids"); db.items.create_index("dropped_by")
db.bosses.create_index("location_id"); db.bosses.create_index("is_dlc")
print("indeksy utworzone")
