"""How long does "how many nodes are within k steps" take on a random graph that is much bigger than the game data?

Every count is checked against a breadth-first search in plain Python. Both databases hold the same graph with an index
on the id. Run it on the containers from docker-compose.yml: python bench/run.py
With --draw it only draws the saved numbers again.
"""

from __future__ import annotations

import json
import platform
import random
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path

import matplotlib.pyplot as plt

from soulsdb import style as kz
from soulsdb.databases import Mongo, Neo4j
from soulsdb.dataset import steps_from

HERE = Path(__file__).parent
SIZES = [1_000, 10_000, 100_000]
MEAN_DEGREE = 4
STEPS = range(1, 7)
STARTS, REPEATS, SEED = 10, 5, 42


def random_graph(size: int, seed: int = SEED) -> dict[int, list[int]]:
    """Undirected graph without loops and double edges, with `MEAN_DEGREE` neighbours on average."""
    rng = random.Random(seed)
    near: dict[int, set[int]] = {node: set() for node in range(size)}
    edges = 0
    while edges < size * MEAN_DEGREE // 2:
        a, b = rng.randrange(size), rng.randrange(size)
        if a != b and b not in near[a]:
            near[a].add(b)
            near[b].add(a)
            edges += 1
    return {node: sorted(others) for node, others in near.items()}


def load_mongo(mongo: Mongo, near: dict[int, list[int]]) -> None:
    nodes = mongo.client["soulsdb_bench"]["nodes"]
    nodes.drop()
    nodes.insert_many({"_id": node, "near": others} for node, others in near.items())


def load_neo4j(neo4j: Neo4j, near: dict[int, list[int]]) -> None:
    clear_neo4j(neo4j)
    neo4j.run("CREATE CONSTRAINT bench_id IF NOT EXISTS FOR (n:Node) REQUIRE n.id IS UNIQUE")
    edges = [[a, b] for a, others in near.items() for b in others if a < b]
    for part in _parts(list(near)):
        neo4j.run("UNWIND $part AS id CREATE (:Node {id: id})", part=part)
    for part in _parts(edges):
        neo4j.run("UNWIND $part AS e MATCH (a:Node {id: e[0]}), (b:Node {id: e[1]}) CREATE (a)-[:LINK]->(b)", part=part)
    # Without this Neo4j keeps the plans made for the smaller graph and scans all nodes to find the start.
    neo4j.run("CALL db.prepareForReplanning()")


def clear_neo4j(neo4j: Neo4j) -> None:
    while neo4j.run("MATCH (n:Node) WITH n LIMIT 10000 DETACH DELETE n RETURN count(*) AS n")[0]["n"]:
        pass


def count_mongo(mongo: Mongo, start: int, steps: int) -> int:
    lookup = {
        "from": "nodes",
        "startWith": "$near",
        "connectFromField": "near",
        "connectToField": "_id",
        "maxDepth": steps - 1,
        "restrictSearchWithMatch": {"_id": {"$ne": start}},
        "as": "found",
    }
    pipeline = [{"$match": {"_id": start}}, {"$graphLookup": lookup}, {"$project": {"n": {"$size": "$found"}}}]
    return next(mongo.client["soulsdb_bench"]["nodes"].aggregate(pipeline))["n"]


def cypher(steps: int) -> str:
    return f"MATCH (s:Node {{id: $start}})-[:LINK*1..{steps}]-(n) WHERE n <> s RETURN count(DISTINCT n) AS n"


def count_neo4j(neo4j: Neo4j, start: int, steps: int) -> int:
    return neo4j.run(cypher(steps), start=start)[0]["n"]


def check_plan(neo4j: Neo4j, steps: int) -> None:
    """Both sides must find the start through an index, otherwise the comparison is unfair."""
    summary = neo4j.driver.execute_query("EXPLAIN " + cypher(steps), start=0, database_="neo4j").summary
    plan = json.dumps(summary.plan)
    assert "NodeUniqueIndexSeek" in plan, plan


def median_ms(count: Callable[[int], int], expected: dict[int, int]) -> float:
    """One round to warm up, then the median of all timed calls."""
    times = []
    for repeat in range(REPEATS + 1):
        for start, wanted in expected.items():
            began = time.perf_counter()
            found = count(start)
            took = time.perf_counter() - began
            assert found == wanted, f"start {start}: {found} instead of {wanted}"
            if repeat:
                times.append(1000 * took)
    return round(statistics.median(times), 2)


def measure() -> dict:
    mongo, neo4j = Mongo(), Neo4j()
    rows = []
    for size in SIZES:
        near = random_graph(size)
        load_mongo(mongo, near)
        load_neo4j(neo4j, near)
        starts = random.Random(SEED).sample([node for node in near if near[node]], STARTS)
        distance = {start: steps_from(start, near) for start in starts}
        for steps in STEPS:
            check_plan(neo4j, steps)
            expected = {s: sum(0 < d <= steps for d in distance[s].values()) for s in starts}
            row = {
                "nodes": size,
                "steps": steps,
                "found": round(statistics.median(expected.values())),
                "mongo_ms": median_ms(lambda s, k=steps: count_mongo(mongo, s, k), expected),
                "neo4j_ms": median_ms(lambda s, k=steps: count_neo4j(neo4j, s, k), expected),
            }
            print(row, flush=True)
            rows.append(row)
    result = {
        "mongo": mongo.version,
        "neo4j": neo4j.version,
        "computer": f"{platform.system()} {platform.machine()}, databases in Docker",
        "mean_degree": MEAN_DEGREE,
        "timed_calls": STARTS * REPEATS,
        "rows": rows,
    }
    clear_neo4j(neo4j)
    neo4j.run("DROP CONSTRAINT bench_id IF EXISTS")
    mongo.client.drop_database("soulsdb_bench")
    mongo.close()
    neo4j.close()
    return result


def draw(result: dict, path: Path) -> None:
    kz.use()
    rows = [row for row in result["rows"] if row["nodes"] == max(SIZES)]
    fig, ax = plt.subplots(figsize=kz.WIDE)
    steps = [row["steps"] for row in rows]
    for key, name, color in (("mongo_ms", "MongoDB", kz.SERIES[0]), ("neo4j_ms", "Neo4j", kz.SERIES[1])):
        values = [row[key] for row in rows]
        ax.plot(steps, values, marker="o", color=color)
        ax.annotate(
            f"{name}, {values[-1]:.1f} ms",
            (steps[-1], values[-1]),
            (10, 0),
            textcoords="offset points",
            color=color,
            va="center",
            fontweight="semibold",
        )
    ax.set_yscale("log")
    ax.set_xticks(steps, [f"{row['steps']}\n{row['found']:,} found" for row in rows])
    ax.set_xlim(0.8, 7.1)
    ax.yaxis.set_major_formatter(lambda value, _: f"{value:g} ms")
    ax.set_xlabel("steps from the start")
    ax.grid(axis="y")
    kz.title(
        ax,
        "Up to three steps MongoDB is faster, from four steps on Neo4j",
        f"Random graph with {max(SIZES):,} nodes, median of {result['timed_calls']} calls, logarithmic scale",
    )
    kz.save(fig, path)


def _parts(rows: list, size: int = 10_000) -> list[list]:
    return [rows[i : i + size] for i in range(0, len(rows), size)]


if __name__ == "__main__":
    saved = HERE / "results.json"
    if "--draw" not in sys.argv:
        saved.write_text(json.dumps(measure(), indent=2) + "\n", encoding="utf-8")
    draw(json.loads(saved.read_text(encoding="utf-8")), HERE / "figure.png")
