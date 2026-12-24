"""Turns the two source files into three small collections of facts: items, bosses and places.

Only names, types, numbers and links are kept. The descriptions in the sources come from the game and from a wiki,
so they are read during the build and never saved.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from soulsdb import sources
from soulsdb.links import Link, PlaceFinder, quality, read_corrections

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"

# In the item list the text for "Large Ember" appears twice, but the item itself is missing.
# Rows 6 to 20, counted from 0, therefore carry the text of the previous item, and the text of row 20 is lost.
FIRST_SHIFTED, LAST_SHIFTED = 6, 20

ITEM_TYPES = {
    "Consumables": "Consumable",
    "Consumble": "Consumable",
    "Projectil": "Projectile",
    "Projectiles": "Projectile",
    "Key Bonfire Items": "Key Bonfire Item",
    "Ore": "Upgrade Material",
    "The Soul of Smough is a boss soul in Dark Souls.": "Soul",
}
# Rewards that the item list knows under another name.
SAME_ITEM = {
    ("Capra Demon", "Key to the Depths"): "Key to Depths",
    ("Gravelord Nito", "Lord Soul (Soul of Gravelord Nito)"): "Gravelord Nito's Soul",
    ("Bed of Chaos", "Lord Soul (The Bed of Chaos)"): "Bed of Chaos' Soul",
    ("Seath the Scaleless", "Bequeathed Lord Soul Shard"): "Soul of Seath the Scaleless",
    ("Four Kings", "Bequeathed Lord Soul Shard"): "Soul of the Four Kings",
}
# How a reward is obtained, recognised by a phrase in the sentence about it. The first match counts.
WAYS = [
    ("severing", "tail"),
    ("first encounter", "first encounter"),
    ("blacksmith", "forge"),
    ("ciaran", "trade"),
    ("purchase", "shop"),
    ("chest", "chest"),
    ("rare drop", "chance"),
    ("randomly", "chance"),
    ("kill smough first", "kill order"),
    ("kill ornstein first", "kill order"),
    ("defeat", "defeat"),
]
SMALL_WORDS = {"of", "the", "a", "an", "and", "to", "in"}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower().replace("&", "and").replace("'", "")).strip("_")


def item_name(raw: str) -> str:
    """'LARGE SOUL OF A PROUD KNIGHTs' becomes 'Large Soul of a Proud Knight'."""
    words = re.sub(r"\((?:DARK SOULS|ITEM)\)", "", raw).lower().split()
    name = " ".join(w if i and w in SMALL_WORDS else w[:1].upper() + w[1:] for i, w in enumerate(words))
    return name.replace("Proud Knights", "Proud Knight")


def reward_name(raw: str) -> str:
    """Drops the count, the final dot and remarks, but keeps the two versions of the same sword apart."""
    name = re.sub(r"\s*\((?:x\d+|miracle|used to create .*|for purchase .*)\)", "", raw).rstrip(".")
    return name.replace("Armor set", "Armor Set")


def way(sentence: str) -> str:
    for phrase, name in WAYS:
        if phrase in sentence.lower():
            return name
    raise ValueError(f"unknown way to get a reward: {sentence}")


def damage_types(raw: list[str]) -> list[str]:
    """Without remarks in brackets. "Normal" and "Heavy Physical" are both physical damage."""
    names = (re.sub(r"\(.*?\)", "", name).strip().lower() for name in raw)
    return sorted({{"normal": "physical", "heavy physical": "physical"}.get(name, name) for name in names})


def known(**values) -> dict:
    """A document without the fields the source does not know."""
    return {key: value for key, value in values.items() if value is not None}


def realigned(rows: list[dict]) -> list[dict]:
    """Gives rows 6 to 20 of the item list their own texts back."""
    fixed = [dict(row) for row in rows]
    for i in range(FIRST_SHIFTED, LAST_SHIFTED):
        fixed[i]["where"] = rows[i + 1]["where"]
    fixed[LAST_SHIFTED]["where"] = []
    return fixed


def build_items(rows: list[dict]) -> list[dict]:
    items = {}
    for row in rows:
        name = item_name(row["name"])
        item = {"_id": f"item_{slug(name)}", "name": name, "type": ITEM_TYPES.get(row["type"], row["type"])}
        items.setdefault(item["_id"], item)  # Titanite Shard is listed twice
    return list(items.values())


def build_rewards(boss: dict, item_ids: dict[str, str]) -> list[dict]:
    """Rewards grouped by the way to get them, with a reference for those that are in the item list."""
    groups: dict[str, dict[str, dict]] = {}
    for group in boss["rewards"]["items"]:
        for raw in group["items"]:
            name = reward_name(SAME_ITEM.get((boss["name"], raw), raw))
            how = "shop" if "for purchase" in raw else way(group["condition"])
            groups.setdefault(how, {})[name] = known(name=name, item_id=item_ids.get(slug(name)))
    return [{"how": how, "items": [items[n] for n in sorted(items)]} for how, items in sorted(groups.items())]


def build_boss(raw: dict, item_ids: dict[str, str]) -> dict:
    souls = raw["rewards"]["souls"]
    enemies = [
        known(name=name, hp_ng=(e.get("hp") or {}).get("ng"), hp_ng_plus=(e.get("hp") or {}).get("ng_plus"))
        for name, e in sorted(raw["enemies"].items())
    ]
    attacks = [
        known(name=a["name"], damage=a.get("damage"), damage_types=damage_types(a["damage_type"]))
        for a in sorted(raw["attacks"], key=lambda a: a["name"])
    ]
    return {
        "_id": f"boss_{slug(raw['name'])}",
        "name": raw["name"],
        "optional": raw["is_optional"],
        "dlc": raw["is_DLC"],
        "place": {"_id": f"place_{slug(raw['location'])}", "name": raw["location"]},
        "souls": {"ng": souls["NG"], "ng_plus": souls["NG+"], "ng_plus_2": souls["NG+2"]},
        "enemies": enemies,
        "attacks": attacks,
        "rewards": build_rewards(raw, item_ids),
    }


def found_links(rows: list[dict], finder: PlaceFinder) -> set[Link]:
    return {
        (f"item_{slug(item_name(row['name']))}", f"place_{slug(place)}")
        for row in rows
        for place in finder(row["where"])
    }


def build(data: Path = DATA) -> dict[str, list[dict]]:
    """Read the sources, write the three collections and the quality of the item links."""
    rows, raw_bosses = sources.raw_items(), sources.raw_bosses()
    places = {b["location"]: {"_id": f"place_{slug(b['location'])}", "name": b["location"]} for b in raw_bosses}
    items = build_items(rows)
    bosses = [build_boss(raw, {slug(i["name"]): i["_id"] for i in items}) for raw in raw_bosses]

    finder = PlaceFinder(places)
    corrections = {(c.item, c.place) for c in read_corrections(data / "link_corrections.csv")}
    rule = found_links(realigned(rows), finder)
    if unused := corrections - rule:
        raise ValueError(f"corrections that change nothing: {sorted(unused)}")
    links = rule - corrections

    for item in items:
        item["place_ids"] = sorted(place for i, place in links if i == item["_id"])
        item["boss_ids"] = sorted(b["_id"] for b in bosses if item["_id"] in given(b))
    collections = {
        "items": sorted(items, key=lambda d: d["_id"]),
        "bosses": sorted(bosses, key=lambda d: d["_id"]),
        "places": [
            place
            | {
                "item_ids": sorted(i for i, p in links if p == place["_id"]),
                "boss_ids": sorted(b["_id"] for b in bosses if b["place"]["_id"] == place["_id"]),
            }
            for place in sorted(places.values(), key=lambda d: d["_id"])
        ],
    }
    checksums = []
    for name, documents in collections.items():
        text = "".join(json.dumps(d, ensure_ascii=False) + "\n" for d in documents)
        (data / f"{name}.jsonl").write_text(text, encoding="utf-8")
        checksums.append(f"{hashlib.sha256(text.encode()).hexdigest()}  {name}.jsonl\n")
    (data / "SHA256SUMS").write_text("".join(checksums), encoding="utf-8")
    submitted = {tuple(line.split(",")) for line in (data / "submitted_links.csv").read_text().split()[1:]}
    shifted = {f"item_{slug(item_name(row['name']))}" for row in rows[FIRST_SHIFTED : LAST_SHIFTED + 1]}
    wrong, missed = submitted - links, links - submitted
    wrong_shifted = {link for link in wrong if link[0] in shifted}
    missed_shifted = {link for link in missed if link[0] in shifted}
    report = {
        "submitted": quality(submitted, links),
        "rule on shifted rows": quality(found_links(rows, finder), links),
        "rule on repaired rows": quality(rule, links),
        "corrections": len(corrections),
        "submitted wrong links": {
            "shifted rows": len(wrong_shifted),
            "place mentioned in passing": len(wrong & corrections - wrong_shifted),
            "spelling": len(wrong - corrections - wrong_shifted),
        },
        "submitted missed links": {"shifted rows": len(missed_shifted), "spelling": len(missed - missed_shifted)},
    }
    (data / "link_quality.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return collections


def given(boss: dict) -> set[str]:
    """Ids of the listed items a boss gives in any way."""
    return {item["item_id"] for group in boss["rewards"] for item in group["items"] if "item_id" in item}
