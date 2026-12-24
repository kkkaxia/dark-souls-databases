"""The answers computed in plain Python, without a database. Both databases have to agree with them."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Iterable

from soulsdb.dataset import Dataset, steps_from

Rows = list[dict]


def items_of_a_place(data: Dataset, place: str) -> Rows:
    [wanted] = [p["_id"] for p in data.places if p["name"] == place]
    rows = [{"item": i["name"], "type": i["type"]} for i in data.items if wanted in i["place_ids"]]
    return sorted(rows, key=lambda row: row["item"])


def places_with_most_items(data: Dataset, top: int) -> Rows:
    rows = [{"place": p["name"], "items": len(p["item_ids"]), "bosses": len(p["boss_ids"])} for p in data.places]
    return _first_ranks(rows, "items", top)


def strong_enemies(data: Dataset, hp: int) -> Rows:
    rows = [
        {"boss": b["name"], "enemy": e["name"], "hp": e["hp_ng"]}
        for b in data.bosses
        for e in b["enemies"]
        if "hp_ng" in e and e["hp_ng"] >= hp
    ]
    return sorted(rows, key=lambda row: (-row["hp"], row["enemy"]))


def souls_by_place(data: Dataset, top: int) -> Rows:
    souls, bosses = Counter(), Counter()
    for boss in data.bosses:
        souls[boss["place"]["name"]] += boss["souls"]["ng"]
        bosses[boss["place"]["name"]] += 1
    return _first_ranks([{"place": p, "souls": souls[p], "bosses": bosses[p]} for p in souls], "souls", top)


def damage_types(data: Dataset) -> Rows:
    attacks, bosses = Counter(), defaultdict(set)
    for boss in data.bosses:
        for attack in boss["attacks"]:
            for damage in attack["damage_types"]:
                attacks[damage] += 1
                bosses[damage].add(boss["name"])
    return [{"damage": d, "attacks": n, "bosses": len(bosses[d])} for d, n in _most_common(attacks)]


def items_by_type(data: Dataset) -> Rows:
    return [{"type": name, "items": n} for name, n in _most_common(Counter(i["type"] for i in data.items))]


def who_gives_an_item(data: Dataset, item: str) -> Rows:
    rows = [
        {"boss": b["name"], "place": b["place"]["name"], "how": way["how"]}
        for b in data.bosses
        for way in b["rewards"]
        if any(reward["name"] == item for reward in way["items"])
    ]
    return sorted(rows, key=lambda row: (row["boss"], row["how"]))


def boss_card(data: Dataset, boss: str) -> Rows:
    found = _boss(data, boss)
    return [
        {
            "name": found["name"],
            "optional": found["optional"],
            "dlc": found["dlc"],
            "place": {"name": found["place"]["name"]},
            "souls": found["souls"],
            "enemies": found["enemies"],
            "attacks": found["attacks"],
            "rewards": [
                {"how": way["how"], "items": [{"name": reward["name"]} for reward in way["items"]]}
                for way in found["rewards"]
            ],
        }
    ]


def rewards_by_way(data: Dataset, boss: str) -> Rows:
    return [
        {"how": way["how"], "rewards": [reward["name"] for reward in way["items"]]}
        for way in _boss(data, boss)["rewards"]
    ]


def same_items_elsewhere(data: Dataset, boss: str) -> Rows:
    start = _boss(data, boss)
    items = [i for i in data.items if start["_id"] in i["boss_ids"]]
    rows = []
    for other in sorted(data.bosses, key=lambda b: b["name"]):
        shared = sorted(i["name"] for i in items if other["place"]["_id"] in i["place_ids"])
        if shared and other is not start:
            rows.append({"boss": other["name"], "place": other["place"]["name"], "items": shared})
    return rows


def shortest_path(data: Dataset, start: str, end: str) -> Rows:
    """All nodes on the shortest paths, grouped by their distance from the start."""
    near, names = data.graph(), data.names()
    first, last = _boss(data, start)["_id"], _boss(data, end)["_id"]
    ahead, back = steps_from(first, near), steps_from(last, near)
    if last not in ahead:
        return []
    levels = defaultdict(list)
    for node, step in ahead.items():
        if step + back[node] == ahead[last]:
            levels[step].append(names[node])
    return [{"step": step, "names": sorted(levels[step])} for step in sorted(levels)]


def reachable_places(data: Dataset, place: str) -> Rows:
    """Places that can be reached by going to another place where the same item can be found."""
    [start] = [p for p in data.places if p["name"] == place]
    items = {p["_id"]: set(p["item_ids"]) for p in data.places}
    near = {a: [b for b in items if a != b and items[a] & items[b]] for a in items}
    names = data.names()
    hops = steps_from(start["_id"], near)
    rows = [{"place": names[p], "hops": n} for p, n in hops.items() if n]
    return sorted(rows, key=lambda row: (row["hops"], row["place"]))


ANSWERS: dict[str, Callable[..., Rows]] = {
    function.__name__: function
    for function in (
        items_of_a_place,
        places_with_most_items,
        strong_enemies,
        souls_by_place,
        damage_types,
        items_by_type,
        who_gives_an_item,
        boss_card,
        rewards_by_way,
        same_items_elsewhere,
        shortest_path,
        reachable_places,
    )
}


def _boss(data: Dataset, name: str) -> dict:
    [boss] = [b for b in data.bosses if b["name"] == name]
    return boss


def _most_common(counts: Counter) -> Iterable[tuple[str, int]]:
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))


def _first_ranks(rows: Rows, by: str, top: int) -> Rows:
    """Rows with rank up to `top`. Equal values share a rank, so a tie is never cut in half."""
    ranked = [row | {"rank": 1 + sum(other[by] > row[by] for other in rows)} for row in rows]
    return sorted((row for row in ranked if row["rank"] <= top), key=lambda row: (row["rank"], row["place"]))
