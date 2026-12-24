"""Commands: build, load, ask, compare, figures."""

from __future__ import annotations

import argparse
import json
from contextlib import closing

from neo4j.exceptions import ServiceUnavailable
from pymongo.errors import ServerSelectionTimeoutError

from soulsdb.dataset import Dataset


def build(args) -> None:
    from soulsdb.build import build as build_data
    from soulsdb.compare import example_answers

    collections = build_data()
    example_answers(Dataset.read())
    print(", ".join(f"{len(documents)} {name}" for name, documents in collections.items()))


def load(args) -> None:
    from soulsdb.databases import Mongo, Neo4j

    data = Dataset.read()
    for name, database in (("MongoDB", Mongo), ("Neo4j", Neo4j)):
        with closing(database()) as connection:
            print(f"{name} {connection.version}: {connection.load(data)}")


def ask(args) -> None:
    from soulsdb.databases import Mongo, Neo4j
    from soulsdb.questions import question

    asked = question(args.number)
    names = list(asked.params)
    if len(args.value) > len(names):
        raise SystemExit(f"Question {args.number} takes these values: {', '.join(names) or 'none'}")
    given = {name: type(asked.params[name])(value) for name, value in zip(names, args.value, strict=False)}
    params = asked.params | given
    print(asked.name.replace("_", " "), params or "")
    if args.database == "python":
        rows = asked.expected(Dataset.read(), params)
    else:
        with closing({"mongo": Mongo, "neo4j": Neo4j}[args.database]()) as connection:
            rows = connection.ask(asked, params)
    for row in rows:
        print(json.dumps(row, ensure_ascii=False))
    print(f"{len(rows)} rows from {args.database}")


def compare(args) -> None:
    from soulsdb import compare as comparison
    from soulsdb.databases import Mongo, Neo4j
    from soulsdb.questions import all_questions

    with closing(Mongo()) as mongo, closing(Neo4j()) as neo4j:
        result = comparison.compare(Dataset.read(), mongo, neo4j, all_questions())
    print(comparison.report(result))
    if args.save:
        comparison.save(result)
    raise SystemExit(1 if result["different"] else 0)


def figures(args) -> None:
    from soulsdb.figures import draw_all
    from soulsdb.page import build_page

    for path in (*draw_all(), build_page(Dataset.read())):
        print(path)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="soulsdb", description="The same facts in MongoDB and Neo4j")
    commands = parser.add_subparsers(required=True, metavar="command")
    commands.add_parser("build", help="make data/ again from the two public sources").set_defaults(run=build)
    commands.add_parser("load", help="put data/ into both databases").set_defaults(run=load)
    one = commands.add_parser("ask", help="ask one question, e.g. ask 11 'Pinwheel' 'Four Kings'")
    one.add_argument("number", type=int)
    one.add_argument("value", nargs="*", help="parameters, the example from the question if left out")
    one.add_argument("--database", choices=["mongo", "neo4j", "python"], default="neo4j")
    one.set_defaults(run=ask)
    everything = commands.add_parser("compare", help="ask everything and compare with plain Python")
    everything.add_argument("--save", action="store_true", help="write results/compare.json")
    everything.set_defaults(run=compare)
    commands.add_parser("figures", help="draw the pictures and build docs/index.html").set_defaults(run=figures)
    args = parser.parse_args(argv)
    try:
        args.run(args)
    except (ServiceUnavailable, ServerSelectionTimeoutError):
        raise SystemExit("A database does not answer. Start both with: docker compose up -d --wait") from None
