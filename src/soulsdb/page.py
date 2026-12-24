"""Builds docs/index.html: the graph and the answers to five questions in one file that loads nothing."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import pairwise, product
from pathlib import Path

from soulsdb.build import ROOT
from soulsdb.dataset import Dataset
from soulsdb.figures import short
from soulsdb.layout import positions
from soulsdb.questions import question
from soulsdb.reference import Rows, items_of_a_place

TEMPLATE = Path(__file__).with_name("web") / "page.html"
SCALE = 500
Pairs = Iterable[tuple[str, str]]
LABELS = {"start": "From", "end": "To", "place": "Place", "item": "Item", "boss": "Boss"}


@dataclass(frozen=True)
class Shown:
    """A question on the page. `links` are the pairs of names the answer goes through, `lines` is the answer as text."""

    number: int
    title: str
    unit: tuple[str, str]
    click: str
    links: Callable[[Dataset, dict, Rows], Pairs]
    lines: Callable[[Rows], list[tuple[str, str]]]
    note: str = ""


def _path_links(data: Dataset, params: dict, rows: Rows) -> Pairs:
    return [pair for a, b in pairwise(rows) for pair in product(a["names"], b["names"])]


def _elsewhere_links(data: Dataset, params: dict, rows: Rows) -> Pairs:
    for row in rows:
        yield row["boss"], row["place"]
        for item in row["items"]:
            yield from ((params["boss"], item), (item, row["place"]))


def _first_hop_links(data: Dataset, params: dict, rows: Rows) -> Pairs:
    near = [params["place"], *(row["place"] for row in rows if row["hops"] == 1)]
    return product([row["item"] for row in items_of_a_place(data, params["place"])], near)


QUESTIONS = [
    Shown(
        11,
        "Shortest path between two bosses",
        ("step", "steps"),
        "boss",
        _path_links,
        lambda rows: [(f"step {row['step']}" if row["step"] else "start", ", ".join(row["names"])) for row in rows],
    ),
    Shown(
        1,
        "Items found in a place",
        ("item", "items"),
        "place",
        lambda data, params, rows: [(row["item"], params["place"]) for row in rows],
        lambda rows: [("", f"{row['item']} ({row['type']})") for row in rows],
    ),
    Shown(
        7,
        "Bosses that give an item",
        ("boss", "bosses"),
        "item",
        lambda data, params, rows: [(row["boss"], params["item"]) for row in rows],
        lambda rows: [("", f"{row['boss']} ({row['how']})") for row in rows],
    ),
    Shown(
        10,
        "Rewards of a boss found elsewhere",
        ("other boss there", "other bosses there"),
        "",
        _elsewhere_links,
        lambda rows: [("", f"{row['place']}, {row['boss']}: {', '.join(row['items'])}") for row in rows],
    ),
    Shown(
        12,
        "Places linked by shared items",
        ("place", "places"),
        "",
        _first_hop_links,
        lambda rows: [(f"{row['hops']} hop{'s' * (row['hops'] > 1)}", row["place"]) for row in rows],
        "The lines in the graph show only the first hop.",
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
        if "|".join(reversed(params.values())) in answers and len(params) > 1:
            continue  # the page reads a path backwards for the opposite direction
        rows = asked.expected(data, params)
        if rows and set(params.values()) <= order.keys():
            pairs = {frozenset(pair) for pair in shown.links(data, params, rows)}
            lit = {*params.values(), *(name for pair in pairs for name in pair)}
            lit |= {row["place"] for row in rows if "hops" in row}
            answers["|".join(params.values())] = {
                "nodes": sorted(order[name] for name in lit),
                "links": [i for i, link in enumerate(links) if frozenset(link) in pairs],
                "rows": shown.lines(rows),
            }
    values = sorted({name for key in answers for name in key.split("|")})
    return {
        "title": shown.title,
        "unit": shown.unit,
        "click": shown.click,
        "note": shown.note,
        "mongo": asked.mongo,
        "cypher": asked.cypher,
        "params": [{"label": LABELS[name], "first": first, "values": values} for name, first in asked.params.items()],
        "answers": answers,
    }


def build_page(data: Dataset, path: Path = ROOT / "docs" / "index.html") -> Path:
    body = json.dumps(page_data(data), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    path.write_text(TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/", body), encoding="utf-8")
    return path
