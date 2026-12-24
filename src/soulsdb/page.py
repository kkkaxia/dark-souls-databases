"""Builds docs/index.html: the graph and the answers to five questions in one file that loads nothing."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from soulsdb.build import ROOT
from soulsdb.dataset import Dataset
from soulsdb.figures import short
from soulsdb.layout import positions
from soulsdb.questions import question
from soulsdb.reference import Rows, items_of_a_place

TEMPLATE = Path(__file__).with_name("web") / "page.html"
SCALE = 500
LABELS = {"start": "From", "end": "To", "place": "Place", "item": "Item", "boss": "Boss"}


@dataclass(frozen=True)
class Shown:
    """A question on the page. `lit` names the highlighted nodes, `lines` is the answer as text."""

    number: int
    title: str
    unit: tuple[str, str]
    click: str
    lit: Callable[[Rows], list[str]]
    lines: Callable[[Rows], list[tuple[str, str]]]


QUESTIONS = [
    Shown(
        11,
        "Shortest path between two bosses",
        ("step", "steps"),
        "boss",
        lambda rows: [name for row in rows for name in row["names"]],
        lambda rows: [(f"step {row['step']}" if row["step"] else "start", ", ".join(row["names"])) for row in rows],
    ),
    Shown(
        1,
        "Items found in a place",
        ("item", "items"),
        "place",
        lambda rows: [row["item"] for row in rows],
        lambda rows: [("", f"{row['item']} ({row['type']})") for row in rows],
    ),
    Shown(
        7,
        "Bosses that give an item",
        ("boss", "bosses"),
        "item",
        lambda rows: [row["boss"] for row in rows],
        lambda rows: [("", f"{row['boss']} ({row['how']})") for row in rows],
    ),
    Shown(
        10,
        "Rewards of a boss found elsewhere",
        ("other boss there", "other bosses there"),
        "",
        lambda rows: [name for row in rows for name in (row["boss"], row["place"], *row["items"])],
        lambda rows: [("", f"{row['place']}, {row['boss']}: {', '.join(row['items'])}") for row in rows],
    ),
    Shown(
        12,
        "Places linked by shared items",
        ("place", "places"),
        "",
        lambda rows: [row["place"] for row in rows],
        lambda rows: [(f"{row['hops']} hop{'s' * (row['hops'] > 1)}", row["place"]) for row in rows],
    ),
]


def page_data(data: Dataset) -> dict:
    at, names = positions(data), data.names()
    order = {names[node]: i for i, node in enumerate(at)}
    links = sorted((names[a], names[b]) for a, b in data.relationships())
    return {
        "nodes": [
            [names[node], short(names[node]), node.split("_", 1)[0], round(x * SCALE), round(-y * SCALE)]
            for node, (x, y) in at.items()
        ],
        "links": [[order[a], order[b]] for a, b in links],
        "questions": [_question(data, shown, order, links) for shown in QUESTIONS],
    }


def _question(data: Dataset, shown: Shown, order: dict[str, int], links: list[tuple[str, str]]) -> dict:
    asked = question(shown.number)
    answers = {}
    for params in asked.variants(data):
        rows = asked.expected(data, params)
        if rows and set(params.values()) <= order.keys():
            lit = {*params.values(), *shown.lit(rows)}
            if asked.name == "reachable_places":
                lit |= {row["item"] for row in items_of_a_place(data, params["place"])}
            answers["|".join(params.values())] = {
                "nodes": sorted(order[name] for name in lit),
                "links": [i for i, link in enumerate(links) if _is_lit(link, lit, rows)],
                "rows": shown.lines(rows),
            }
    values = sorted({name for key in answers for name in key.split("|")})
    return {
        "title": shown.title,
        "unit": shown.unit,
        "click": shown.click,
        "mongo": asked.mongo,
        "cypher": asked.cypher,
        "params": [{"label": LABELS[name], "first": first, "values": values} for name, first in asked.params.items()],
        "answers": answers,
    }


def _is_lit(link: tuple[str, str], lit: set[str], rows: Rows) -> bool:
    """Links between highlighted nodes. On a path only those that lead one step further."""
    if not set(link) <= lit:
        return False
    if "step" not in rows[0]:
        return True
    step = {name: row["step"] for row in rows for name in row["names"]}
    return abs(step[link[0]] - step[link[1]]) == 1


def build_page(data: Dataset, path: Path = ROOT / "docs" / "index.html") -> Path:
    body = json.dumps(page_data(data), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    path.write_text(TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/", body), encoding="utf-8")
    return path
