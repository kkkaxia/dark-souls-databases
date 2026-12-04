"""Kontrola danych źródłowych projektu B (Lab. 4, JSON Lines): ile wpisów nagród bossów ma odpowiednik w kolekcji
items, a które go nie mają. Tylko odczyt plików.

Użycie:
    python3 skrypty/kontrola_danych.py <katalog_z_json>
    (katalog z items.json i bosses.json; w archiwum projektu: zrodla, w folderze laboratorium:
    materialy/darksouls_project/data; wynik zapisany w wyniki/dane_kontrola.txt)
"""
import json
import sys
from pathlib import Path


def wczytaj(katalog, nazwa):
    with open(Path(katalog) / f"{nazwa}.json", encoding="utf-8") as f:
        return [json.loads(linia) for linia in f if linia.strip()]


def main(katalog):
    bosses, items = wczytaj(katalog, "bosses"), wczytaj(katalog, "items")
    id_item = {i["_id"] for i in items}
    wpisy = [(b["name"], it) for b in bosses
             for d in (b.get("rewards") or {}).get("drops") or [] for it in d.get("items") or []]
    z_odp = [(b, it) for b, it in wpisy if it.get("item_id") in id_item]
    bez = [(b, it) for b, it in wpisy if it.get("item_id") not in id_item]
    print(f"dokumenty: items {len(items)}, bosses {len(bosses)}")
    print(f"wpisy nagród bossów (rewards.drops[].items[]): {len(wpisy)}")
    print(f"  z odpowiednikiem w items (item_id): {len(z_odp)}, różnych par boss–przedmiot: "
          f"{len({(b, it['item_id']) for b, it in z_odp})}")
    print(f"  bez odpowiednika (item_id = null): {len(bez)}")
    for b, it in bez:
        print(f"    {b}: {it.get('name')}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "materialy/darksouls_project/data")
