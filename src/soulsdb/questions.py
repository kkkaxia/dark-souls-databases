"""Reads the questions: a query for MongoDB, a query for Neo4j and the parameters they share."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from soulsdb import jsliteral
from soulsdb.build import ROOT
from soulsdb.dataset import Dataset
from soulsdb.reference import ANSWERS, Rows

QUESTIONS = ROOT / "questions"
_WORD = re.compile(r"\"[^\"]*\"|'[^']*'|\$*[A-Za-z_][\w.]*|\d+")
_COMMENT = re.compile(r"//[^\n]*")
_CONSTANT = re.compile(r"^const (\w+)\s*=", re.M)
_CALL = re.compile(r"^db\.(\w+)\.(aggregate|find)\(", re.M)


@dataclass(frozen=True)
class MongoQuery:
    collection: str
    method: str
    arguments: list


@dataclass(frozen=True)
class Question:
    folder: Path

    @property
    def name(self) -> str:
        return self.folder.name.split("_", 1)[1]

    @property
    def number(self) -> int:
        return int(self.folder.name.split("_", 1)[0])

    @property
    def mongo(self) -> str:
        return (self.folder / "mongo.js").read_text(encoding="utf-8")

    @property
    def cypher(self) -> str:
        return (self.folder / "neo4j.cypher").read_text(encoding="utf-8")

    @property
    def params(self) -> dict:
        """The example written at the top of mongo.js."""
        return {name: jsliteral.constant(self.mongo, name) for name in _CONSTANT.findall(self.mongo)}

    def mongo_query(self, params: dict) -> MongoQuery:
        """The call in mongo.js with the given values in place of its constants."""
        call = _CALL.search(self.mongo)
        return MongoQuery(call[1], call[2], jsliteral.arguments(self.mongo, call.end(), params))

    def expected(self, data: Dataset, params: dict | None = None) -> Rows:
        return ANSWERS[self.name](data, **(self.params if params is None else params))

    def variants(self, data: Dataset) -> Iterator[dict]:
        """Every value of the parameters that makes sense for the data."""
        names = list(self.params)
        bosses = [b["name"] for b in data.bosses]
        values = {
            "place": [p["name"] for p in data.places],
            "item": [i["name"] for i in data.items],
            "boss": bosses,
            "top": range(1, len(data.places) + 1),
            "hp": sorted({e["hp_ng"] for b in data.bosses for e in b["enemies"] if "hp_ng" in e}),
        }
        if names == ["start", "end"]:
            yield from ({"start": a, "end": b} for a, b in combinations(bosses, 2))
        elif names:
            yield from ({names[0]: value} for value in values[names[0]])
        else:
            yield {}


def words(query: str) -> int:
    """Length of a query: names, keywords and values, without brackets, comments and parameter lines."""
    code = "\n".join(line for line in _COMMENT.sub("", query).splitlines() if not line.startswith("const "))
    return len(_WORD.findall(code))


def all_questions(folder: Path = QUESTIONS) -> list[Question]:
    return [Question(path.parent) for path in sorted(folder.glob("*/mongo.js"))]


def question(number: int) -> Question:
    for found in all_questions():
        if found.number == number:
            return found
    raise SystemExit(f"There is no question {number}, choose 1 to {len(all_questions())}.")
