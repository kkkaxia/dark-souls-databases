#!/usr/bin/env python3
"""Wykonuje wszystkie zapytania z queries/queries.json w PyMongo i wypisuje wyniki.
Uruchom: py scripts/run_queries.py [--uri ...] [--only Q03]"""
import argparse, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--uri", default="mongodb://localhost:27017")
ap.add_argument("--only")
a = ap.parse_args()
from pymongo import MongoClient
db = MongoClient(a.uri)["darksouls_db"]
for q in json.load(open(ROOT / "queries" / "queries.json", encoding="utf-8")):
    if a.only and q["id"] != a.only: continue
    c = db[q["coll"]]
    if q["kind"] == "find":
        cur = c.find(q["filter"], q["projection"])
        if "sort" in q: cur = cur.sort(list(q["sort"].items()))
        if "limit" in q: cur = cur.limit(q["limit"])
        res = list(cur)
    else:
        res = list(c.aggregate(q["pipeline"]))
    print(f"\n=== {q['id']} ({q['kind']}, {q['coll']}) -> {len(res)} wynikow\n{q['desc']}")
    for r in res[:15]: print("  ", json.dumps(r, ensure_ascii=False, default=str)[:220])
