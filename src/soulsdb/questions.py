"""Reads the questions: a query for MongoDB, a query for Neo4j and the parameters they share."""

from __future__ import annotations

import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from difflib import get_close_matches
from itertools import permutations
from pathlib import Path

from soulsdb import jsliteral
from soulsdb.build import ROOT
from soulsdb.dataset import Dataset
from soulsdb.reference import ANSWERS, Rows

QUESTIONS = ROOT / "questions"
LARGEST = 999_999_999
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
        """Every value of the parameters that can change the answer, for paths every pair in both directions."""
        names = list(self.params)
        for values in permutations(_values(names[0], data), len(names)) if names else [()]:
            yield dict(zip(names, values, strict=True))

    def with_values(self, given: Sequence[str], data: Dataset) -> dict:
        """The example with values typed by a person in place of its own. Stops when a value makes no sense."""
        params = self.params
        if len(given) > len(params):
            raise SystemExit(f"Question {self.number} takes these values: {', '.join(params) or 'none'}")
        for name, value in zip(list(params), given, strict=False):
            params[name] = _number(name, value) if isinstance(params[name], int) else _name(name, value, data)
        if len(params) > 1 and len(set(params.values())) == 1:
            raise SystemExit("Choose two different bosses.")
        return params


def _values(param: str, data: Dataset) -> list:
    if param == "place":
        return [p["name"] for p in data.places]
    if param == "item":
        return sorted({i["name"] for i in data.items} | data.rewards())
    if param == "top":
        return list(range(1, len(data.places) + 1))
    if param == "hp":  # also a value below all enemies and one above them
        known = {e["hp_ng"] for b in data.bosses for e in b["enemies"] if "hp_ng" in e}
        return sorted(known | {0, max(known) + 1})
    return [b["name"] for b in data.bosses]


def _number(param: str, value: str) -> int:
    if not re.fullmatch(r"[0-9]{1,9}", value):
        raise SystemExit(f"{param} has to be a whole number from 0 to {LARGEST}, not {value!r}")
    return int(value)


def _name(param: str, value: str, data: Dataset) -> str:
    names = _values(param, data)
    if value in names:
        return value
    similar = get_close_matches(value, names, cutoff=0.5)
    kind = "boss" if param in ("start", "end") else param
    raise SystemExit(f"There is no {kind} {value!r}." + (f" Similar names: {', '.join(similar)}" if similar else ""))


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
