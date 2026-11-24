#!/usr/bin/env python3
"""Przygotowanie danych Dark Souls 1 -> JSON Lines dla MongoDB (baza darksouls_db).

Wejscie : raw/bossData.json, raw/souls_items_raw.json
Wyjscie : data/items.json, data/bosses.json, data/locations.json (JSON Lines),
          data/cleaning_report.json
Uruchom : py scripts/prepare_data.py     (tylko biblioteka standardowa)
"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "raw", ROOT / "data"
OUT.mkdir(exist_ok=True)
report = {"item_fixes": [], "dropped_duplicates": [], "unmatched_reward_items": []}

# ---------- helpers ----------
def slug(s):
    s = s.lower().replace("&", "and").replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")

def norm(s):
    s = s.lower().replace("’", "'")
    s = re.sub(r"\(.*?\)", "", s)
    return re.sub(r"[^a-z0-9 ]", "", s).strip()

SMALL = {"of", "the", "a", "an", "and", "to", "in"}
def title(name):
    words = name.strip().lower().split()
    out = []
    for i, w in enumerate(words):
        if w.startswith("("):
            out.append("(" + w[1:2].upper() + w[2:])
        else:
            out.append(w if (w in SMALL and i) else w[:1].upper() + w[1:])
    t = " ".join(out)
    return re.sub(r"\bKnights\b$", "Knight", t) if t.endswith("Proud Knights") else t

TYPE_MAP = {
    "Consumables": "Consumable", "Consumable": "Consumable", "Consumble": "Consumable",
    "Projectil": "Projectile", "Projectiles": "Projectile",
    "Key Bonfire Items": "Key Bonfire Item", "Key Bonfire Item": "Key Bonfire Item",
    "Ore": "Upgrade Material",
}
def ordered(d, prefix):
    """{'Usage':..,'Usage2':..} -> lista tekstow w kolejnosci numeracji."""
    def k(key):
        m = re.search(r"(\d+)", key)
        return int(m.group(1)) if m else 0
    vals = [v.strip() for key, v in sorted(d.items(), key=lambda kv: k(kv[0])) if isinstance(v, str) and v.strip()]
    return vals

def norm_damage(types):
    """Ujednolicenie wartosci damage_type (zrodlo ma rozne wielkosci liter i dopiski w nawiasach)."""
    out = []
    for t in types:
        t = re.sub(r"\(.*?\)", "", t).strip().lower()
        t = {"heavy physical": "physical"}.get(t, t)
        if t and t not in out:
            out.append(t)
    return out

# ---------- wczytanie ----------
raw_items = json.load(open(RAW / "souls_items_raw.json", encoding="utf-8"))
raw_bosses = json.load(open(RAW / "bossData.json", encoding="utf-8"))

# ---------- LOCATIONS (z pola location bossow) ----------
loc_names = sorted({b["location"] for b in raw_bosses})
# aliasy do dopasowania tekstu 'availability' (skroty nazw wlasnych z tych samych lokacji)
ALIASES = {
    "The Depths": ["the depths", "depths"],
    "The Catacombs": ["the catacombs", "catacombs"],
    "The Abyss": ["the abyss"],
    "The Duke's Archives & Crystal Cave": ["duke's archives", "dukes archives", "crystal cave"],
    "Northern Undead Asylum (Revisited)": [],
    "Oolacile Township Colosseum": ["oolacile township"],
}
def aliases(name):
    if name in ALIASES:
        return ALIASES[name]
    base = re.sub(r"\(.*?\)", "", name).strip().lower()
    return [base, base.replace("'", "")]
locations = {n: {"_id": "loc_" + slug(n), "name": n, "boss_ids": [], "item_ids": []} for n in loc_names}

# ---------- BOSSES ----------
bosses = []
for b in raw_bosses:
    bid = "boss_" + slug(b["name"])
    # hp bywa null w zrodle (np. Undead Attack Dogs) - zachowujemy null jako brak danych
    enemies = [{"name": n, "hp_ng": (e.get("hp") or {}).get("ng"),
                "hp_ng_plus": (e.get("hp") or {}).get("ng_plus"),
                "description": e["description"]} for n, e in b["enemies"].items()]
    souls = b["rewards"]["souls"]
    doc = {
        "_id": bid, "name": b["name"], "kind": b["type"],
        "is_optional": b["is_optional"], "is_dlc": b["is_DLC"],
        "location_id": locations[b["location"]]["_id"], "location_name": b["location"],
        "lore": {"title": b["lore"]["title"], "description": b["lore"]["description"],
                 "connections": b["lore"]["connections"]},
        "enemies": enemies,
        "phases": [{"trigger": p["trigger"], "effect": p["effect"]} for p in b["phase_logic"]],
        "attacks": [{"name": a["name"], "type": a["type"], "description": a["description"],
                     "damage_type": a["damage_type"],
                     "damage_types_normalized": norm_damage(a["damage_type"]),
                     "damage": a.get("damage"),
                     "recommended_response": a.get("recommended_response"),
                     "player_cue": a.get("player_cue"), "notes": a.get("notes")} for a in b["attacks"]],
        "resistances": b["resistances"],
        "rewards": {"souls": {"ng": souls["NG"], "ng_plus": souls["NG+"], "ng_plus_2": souls["NG+2"]},
                    "drops": []},
        "strategy": b["strategy"], "theories": b["theories"], "notes": b["notes"],
        "source": {"dataset": "danielpmonteyro/soulsborne", "file": "dark-souls-1/bossData.json"},
    }
    locations[b["location"]]["boss_ids"].append(bid)
    bosses.append((doc, b["rewards"]["items"]))

# ---------- ITEMS ----------
items, seen = [], {}
for r in raw_items:
    name = title(r["Name"])
    if r["Name"] != name.upper():
        report["item_fixes"].append({"name_raw": r["Name"], "name": name, "fix": "nazwa"})
    typ = r["Type"].strip()
    gi = " ".join(r["GeneralInformation"].split())
    if typ.endswith("is a boss soul in Dark Souls."):          # blad w zrodle (SOUL OF SMOUGH)
        report["item_fixes"].append({"name": name, "fix": "type: 'The Soul of Smough is a boss soul...' -> Soul"})
        typ = "Soul"
    if len(gi) < 5:
        report["item_fixes"].append({"name": name, "fix": f"summary '{gi}' odrzucone (smiec w zrodle)"})
        gi = None
    if typ in TYPE_MAP and TYPE_MAP[typ] != typ:
        report["item_fixes"].append({"name": name, "fix": f"type {typ} -> {TYPE_MAP[typ]}"})
    typ = TYPE_MAP.get(typ, typ)
    doc = {
        "_id": "item_" + slug(name), "name": name, "type": typ,
        "description_in_game": " ".join(r["InGameDescription"].split()),
        "summary": gi, "image_url": r["Image"],
        "availability": ordered(json.loads(r["Availability"]), "Availability"),
        "usage": ordered(json.loads(r["Usage"]), "Usage"),
        "notes": ordered(json.loads(r["Notes"]), "Note"),
        "location_ids": [], "dropped_by": [],
        "source": {"dataset": "ThomasLincoln/Souls_API", "file": "src/database/seeds/items.js",
                   "game": "Dark Souls 1"},
    }
    if doc["_id"] in seen:
        report["dropped_duplicates"].append({"name": name, "identical": seen[doc["_id"]] == doc})
        continue
    seen[doc["_id"]] = doc
    items.append(doc)

# ---------- POWIAZANIA item -> location (dopasowanie tekstu availability) ----------
patterns = []
for n, loc in locations.items():
    for a in aliases(n):
        patterns.append((a, loc["_id"]))
patterns.sort(key=lambda p: -len(p[0]))                         # najdluzsze najpierw
for it in items:
    text = " ".join(it["availability"]).lower().replace("’", "'")
    # nazwy wlasne zawierajace 'the abyss' (DLC, boss) - to nie lokacja 'The Abyss'
    for phrase in ("artorias of the abyss", "father of the abyss"):
        text = text.replace(phrase, " " * len(phrase))
    found = []
    for a, lid in patterns:
        m = re.search(r"(?<![a-z])" + re.escape(a) + r"(?![a-z])", text)
        if m:
            text = text[:m.start()] + " " * (m.end() - m.start()) + text[m.end():]   # zuzyj span
            if lid not in found:
                found.append(lid)
    it["location_ids"] = found
    for lid in found:
        next(l for l in locations.values() if l["_id"] == lid)["item_ids"].append(it["_id"])

# ---------- POWIAZANIA boss -> item (dopasowanie nazw) ----------
by_norm = {norm(i["name"]): i for i in items}
# Reczne, jednoznaczne dopasowania (Lord Soul bossa == pozycja 'X Soul' w items; patrz opis w items.summary)
MANUAL = {"lord soul (soul of gravelord nito)": "Gravelord Nito's Soul",
          "lord soul (the bed of chaos)": "Bed of Chaos' Soul"}
for v in MANUAL.values():
    assert norm(v) in by_norm, v
for doc, groups in bosses:
    for g in groups:
        entries = []
        for name in g["items"]:
            base = re.sub(r"\s*\(.*?\)", "", name).strip()
            it = (by_norm[norm(MANUAL[name.lower().strip()])] if name.lower().strip() in MANUAL
                  else by_norm.get(norm(base)))
            entries.append({"name": name, "item_id": it["_id"] if it else None})
            if it:
                if doc["_id"] not in it["dropped_by"]:
                    it["dropped_by"].append(doc["_id"])
            else:
                report["unmatched_reward_items"].append({"boss": doc["name"], "item": name})
        doc["rewards"]["drops"].append({"condition": g["condition"], "items": entries})

# ---------- zapis (JSON Lines) ----------
def dump(path, docs):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")

boss_docs = [d for d, _ in bosses]
loc_docs = list(locations.values())
for l in loc_docs:
    bs = [d for d in boss_docs if d["_id"] in l["boss_ids"]]
    l["has_dlc_boss"] = any(d["is_dlc"] for d in bs)
dump(OUT / "items.json", items)
dump(OUT / "bosses.json", boss_docs)
dump(OUT / "locations.json", loc_docs)

report["counts"] = {"items": len(items), "bosses": len(boss_docs), "locations": len(loc_docs)}
report["items_by_type"] = dict(Counter(i["type"] for i in items))
report["items_with_location_link"] = sum(1 for i in items if i["location_ids"])
report["items_dropped_by_boss"] = sum(1 for i in items if i["dropped_by"])
report["reward_entries_total"] = sum(len(e["items"]) for d in boss_docs for e in d["rewards"]["drops"])
report["reward_entries_matched"] = report["reward_entries_total"] - len(report["unmatched_reward_items"])
json.dump(report, open(OUT / "cleaning_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(json.dumps({k: report[k] for k in ("counts", "items_by_type", "items_with_location_link",
      "items_dropped_by_boss", "reward_entries_total", "reward_entries_matched")}, ensure_ascii=False, indent=1))
