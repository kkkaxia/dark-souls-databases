"""Asks both databases every question with every possible parameter and compares the answers with plain Python."""

from __future__ import annotations

import json
from collections.abc import Iterable
from pathlib import Path

from soulsdb.build import ROOT
from soulsdb.databases import Mongo, Neo4j
from soulsdb.dataset import Dataset
from soulsdb.questions import Question, all_questions, words

RESULT = ROOT / "results" / "compare.json"


def compare(data: Dataset, mongo: Mongo, neo4j: Neo4j, questions: Iterable[Question]) -> dict:
    rows = {}
    for question in questions:
        checked = same_mongo = same_neo4j = 0
        for params in question.variants(data):
            expected = question.expected(data, params)
            checked += 1
            same_mongo += mongo.ask(question, params) == expected
            same_neo4j += neo4j.ask(question, params) == expected
        rows[question.folder.name] = {
            "asked": checked,
            "mongo_same": same_mongo,
            "neo4j_same": same_neo4j,
            "mongo_words": words(question.mongo),
            "cypher_words": words(question.cypher),
        }
    return {
        "mongo": mongo.version,
        "neo4j": neo4j.version,
        "asked": sum(row["asked"] for row in rows.values()),
        "different": sum(2 * row["asked"] - row["mongo_same"] - row["neo4j_same"] for row in rows.values()),
        "questions": rows,
    }


def report(result: dict) -> str:
    lines = [f"{'question':28}{'asked':>7}{'mongo ok':>10}{'neo4j ok':>10}{'words mongo':>13}{'words cypher':>14}"]
    for name, row in result["questions"].items():
        cells = zip(row.values(), (7, 10, 10, 13, 14), strict=True)
        lines.append(f"{name:28}" + "".join(f"{value:>{width}}" for value, width in cells))
    lines.append(f"\n{result['asked']} variants, {result['different']} answers differ from plain Python")
    lines.append(f"MongoDB {result['mongo']}, Neo4j {result['neo4j']}")
    return "\n".join(lines)


def save(result: dict, path: Path = RESULT) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def example_answers(data: Dataset) -> None:
    """Write answer.json next to every question, for the parameters given in the question."""
    for question in all_questions():
        rows = [json.dumps(row, ensure_ascii=False) for row in question.expected(data)]
        body = ",\n".join(f"    {row}" for row in rows)
        text = f'{{\n  "params": {json.dumps(question.params)},\n  "rows": [\n{body}\n  ]\n}}\n'
        (question.folder / "answer.json").write_text(text, encoding="utf-8")
