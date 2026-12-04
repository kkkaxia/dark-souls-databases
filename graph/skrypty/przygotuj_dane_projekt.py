"""Dane projektu zespołowego (Dark Souls) -> pliki CSV dla klauzuli LOAD CSV (Neo4j).

Wejście: pliki JSON Lines z projektu z Laboratorium nr 4 (darksouls_project/data):
    items.json (137), bosses.json (26), locations.json (22)
Wyjście (katalog docelowy, np. projekt/data):
    wezly_item.csv, wezly_boss.csv, wezly_location.csv, wezly_itemtype.csv, wezly_damagetype.csv,
    rel_of_type.csv, rel_found_in.csv, rel_drops.csv, rel_guards.csv, rel_deals.csv

Model grafu:
    (:Item)-[:OF_TYPE]->(:ItemType)
    (:Item)-[:FOUND_IN]->(:Location)          – z pola items.location_ids (dopasowanie heurystyczne z Lab. 4)
    (:Boss)-[:DROPS {condition}]->(:Item)     – z rewards.drops[].items[] z niepustym item_id
    (:Boss)-[:GUARDS]->(:Location)            – z bosses.location_id
    (:Boss)-[:DEALS {attacks, max_damage}]->(:DamageType) – z attacks[].damage_types_normalized

Użycie:
    python3 skrypty/przygotuj_dane_projekt.py <katalog_z_json> <katalog_wyjsciowy>
"""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def wczytaj(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()]


def tekst(s, maks=300):
    """Tekst w jednej linii (LOAD CSV), przycięty do maks znaków."""
    if s is None:
        return ""
    s = " ".join(str(s).split())
    return s if len(s) <= maks else s[: maks - 1].rstrip() + "…"


def zapisz(katalog, nazwa, naglowek, wiersze):
    with open(Path(katalog) / nazwa, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerow(naglowek)
        w.writerows(wiersze)
    return len(wiersze)


def main(wej, wyj):
    wej, wyj = Path(wej), Path(wyj)
    wyj.mkdir(parents=True, exist_ok=True)
    items = wczytaj(wej / "items.json")
    bosses = wczytaj(wej / "bosses.json")
    locs = wczytaj(wej / "locations.json")
    id_item = {i["_id"] for i in items}
    id_loc = {l["_id"] for l in locs}

    n = {}
    n["wezly_item.csv"] = zapisz(wyj, "wezly_item.csv", ["item_id", "name", "type", "summary"],
                                 [[i["_id"], i["name"], i.get("type") or "", tekst(i.get("summary"))] for i in items])

    wiersze_boss = []
    for b in bosses:
        souls = (b.get("rewards") or {}).get("souls") or {}
        hp = [e.get("hp_ng") for e in (b.get("enemies") or []) if isinstance(e.get("hp_ng"), (int, float))]
        wiersze_boss.append([b["_id"], b["name"], b.get("kind") or "", str(bool(b.get("is_optional"))).lower(),
                             str(bool(b.get("is_dlc"))).lower(), souls.get("ng", ""), souls.get("ng_plus", ""),
                             souls.get("ng_plus_2", ""), max(hp) if hp else "", len(b.get("enemies") or []),
                             len(b.get("attacks") or [])])
    n["wezly_boss.csv"] = zapisz(wyj, "wezly_boss.csv",
                                 ["boss_id", "name", "kind", "is_optional", "is_dlc", "souls_ng", "souls_ng_plus",
                                  "souls_ng_plus_2", "hp_ng_max", "enemies", "attacks"], wiersze_boss)

    n["wezly_location.csv"] = zapisz(wyj, "wezly_location.csv", ["loc_id", "name", "has_dlc_boss"],
                                     [[l["_id"], l["name"], str(bool(l.get("has_dlc_boss"))).lower()] for l in locs])

    typy = sorted({i.get("type") for i in items if i.get("type")})
    n["wezly_itemtype.csv"] = zapisz(wyj, "wezly_itemtype.csv", ["name"], [[t] for t in typy])

    ataki = defaultdict(Counter)       # boss -> damage type -> liczba ataków
    maks_obr = defaultdict(dict)       # boss -> damage type -> max damage
    for b in bosses:
        for a in b.get("attacks") or []:
            for t in a.get("damage_types_normalized") or []:
                ataki[b["_id"]][t] += 1
                d = a.get("damage")
                if isinstance(d, (int, float)):
                    maks_obr[b["_id"]][t] = max(maks_obr[b["_id"]].get(t, 0), d)
    rodzaje = sorted({t for c in ataki.values() for t in c})
    n["wezly_damagetype.csv"] = zapisz(wyj, "wezly_damagetype.csv", ["name"], [[t] for t in rodzaje])

    n["rel_of_type.csv"] = zapisz(wyj, "rel_of_type.csv", ["item_id", "type"],
                                  [[i["_id"], i["type"]] for i in items if i.get("type")])

    found = sorted({(i["_id"], l) for i in items for l in (i.get("location_ids") or []) if l in id_loc})
    n["rel_found_in.csv"] = zapisz(wyj, "rel_found_in.csv", ["item_id", "loc_id"], [list(x) for x in found])

    drops = {}
    for b in bosses:
        for d in (b.get("rewards") or {}).get("drops") or []:
            for it in d.get("items") or []:
                if it.get("item_id") in id_item:
                    drops.setdefault((b["_id"], it["item_id"]), tekst(d.get("condition"), 200))
    n["rel_drops.csv"] = zapisz(wyj, "rel_drops.csv", ["boss_id", "item_id", "condition"],
                                [[b, i, c] for (b, i), c in sorted(drops.items())])

    n["rel_guards.csv"] = zapisz(wyj, "rel_guards.csv", ["boss_id", "loc_id"],
                                 [[b["_id"], b["location_id"]] for b in bosses if b.get("location_id") in id_loc])

    n["rel_deals.csv"] = zapisz(wyj, "rel_deals.csv", ["boss_id", "damage_type", "attacks", "max_damage"],
                                [[b, t, c, maks_obr[b].get(t, "")] for b in sorted(ataki) for t, c in sorted(ataki[b].items())])

    for k, v in n.items():
        print(f"{k:24s} {v:4d}")
    oczek = {"wezly_item.csv": 137, "wezly_boss.csv": 26, "wezly_location.csv": 22, "rel_of_type.csv": 137,
             "rel_found_in.csv": 190, "rel_drops.csv": 47, "rel_guards.csv": 26}
    ok = all(n[k] == v for k, v in oczek.items())
    print("KONTROLA:", "OK" if ok else "BŁĄD", "(oczekiwane: " + ", ".join(f"{k}={v}" for k, v in oczek.items()) + ")")
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Użycie: python3 przygotuj_dane_projekt.py <katalog_z_json> <katalog_wyjsciowy>")
    sys.exit(main(sys.argv[1], sys.argv[2]))
