"""The three collections of facts as Python objects, read from the files in `data/`."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path

from soulsdb.build import DATA, given
from soulsdb.links import Link


@dataclass(frozen=True)
class Dataset:
    items: list[dict]
    bosses: list[dict]
    places: list[dict]

    @classmethod
    def read(cls, data: Path = DATA) -> Dataset:
        return cls(*(_lines(data / f"{name}.jsonl") for name in ("items", "bosses", "places")))

    def names(self) -> dict[str, str]:
        return {d["_id"]: d["name"] for d in (*self.items, *self.bosses, *self.places)}

    def rewards(self) -> set[str]:
        """Names of everything a boss gives, also weapons, armour and rings that are not in the item list."""
        return {reward["name"] for boss in self.bosses for way in boss["rewards"] for reward in way["items"]}

    def with_item_places(self, links: Iterable[Link]) -> Dataset:
        """The same data with another list of links between items and places."""
        places_of, items_of = defaultdict(set), defaultdict(set)
        for item, place in links:
            places_of[item].add(place)
            items_of[place].add(item)
        return replace(
            self,
            items=[i | {"place_ids": sorted(places_of[i["_id"]])} for i in self.items],
            places=[p | {"item_ids": sorted(items_of[p["_id"]])} for p in self.places],
        )

    def graph(self) -> dict[str, set[str]]:
        """Neighbours of every boss, item and place. Every relationship can be walked both ways."""
        near: dict[str, set[str]] = {node: set() for node in self.names()}
        for a, b in self.relationships():
            near[a].add(b)
            near[b].add(a)
        return near

    def relationships(self) -> list[tuple[str, str]]:
        """Item and place, boss and item, boss and place."""
        found = [(i["_id"], place) for i in self.items for place in i["place_ids"]]
        gives = [(b["_id"], item) for b in self.bosses for item in sorted(given(b))]
        return found + gives + [(b["_id"], b["place"]["_id"]) for b in self.bosses]


def steps_from(start: str, near: Mapping[str, Iterable[str]]) -> dict[str, int]:
    """Smallest number of relationships from the start to every node that can be reached."""
    steps = {start: 0}
    queue = [start]
    for node in queue:
        for other in near[node]:
            if other not in steps:
                steps[other] = steps[node] + 1
                queue.append(other)
    return steps


def _lines(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
