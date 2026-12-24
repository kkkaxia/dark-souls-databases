"""Finds out where an item can be obtained by looking for place names in the sentences about it."""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

# Spellings used in the item texts. Places not listed here appear under their own name.
SPELLINGS = {
    "The Depths": ["the depths", "depths"],
    "The Catacombs": ["the catacombs", "catacombs"],
    "The Abyss": ["the abyss"],
    "The Duke's Archives & Crystal Cave": ["duke's archives", "duke's archive", "crystal cave"],
    "Tomb of the Giants": ["tomb of the giants", "tomb of giants"],
    "Oolacile Township Colosseum": ["oolacile township"],
    "Northern Undead Asylum": ["northern undead asylum", "undead asylum"],
    "Northern Undead Asylum (Revisited)": [
        "northern undead asylum revisit",
        "northern undead asylum (return)",
        "revisiting the undead asylum",
    ],
}
# Names that contain a place name but mean a boss or the expansion.
NOT_PLACES = ["artorias of the abyss", "father of the abyss"]

Link = tuple[str, str]  # item id, place id


class PlaceFinder:
    """Longer names are tried first, so "Lower Undead Burg" is never read as "Undead Burg"."""

    def __init__(self, places: Iterable[str]):
        self.meaning: dict[str, str | None] = dict.fromkeys(NOT_PLACES)
        for place in places:
            for spelling in SPELLINGS.get(place, [place.lower()]):
                self.meaning[spelling] = place
        longest_first = sorted(self.meaning, key=len, reverse=True)
        self.pattern = re.compile(rf"(?<![a-z])(?:{'|'.join(map(re.escape, longest_first))})(?![a-z])")

    def __call__(self, sentences: Iterable[str]) -> set[str]:
        text = " ".join(sentences).lower().replace("\u2019", "'")
        return {place for found in self.pattern.findall(text) if (place := self.meaning[found])}


@dataclass(frozen=True)
class Correction:
    item: str
    place: str
    reason: str


def read_corrections(path: Path) -> list[Correction]:
    """Links that the rule adds although the sentence only mentions the place in passing."""
    with path.open(encoding="utf-8", newline="") as file:
        return [Correction(row["item"], row["place"], row["reason"]) for row in csv.DictReader(file)]


def quality(found: set[Link], checked: set[Link]) -> dict[str, float]:
    """Compares links found by a rule with the checked ones."""
    right = len(found & checked)
    return {
        "links": len(found),
        "right": right,
        "wrong": len(found) - right,
        "missed": len(checked) - right,
        "precision": round(right / len(found), 3),
        "recall": round(right / len(checked), 3),
    }
