"""Numbers in the texts are the saved ones. A number that is changed in only one place makes a test fail."""

import json
import re
from collections import Counter
from itertools import combinations

import pytest

from soulsdb.build import DATA, FIRST_SHIFTED, LAST_SHIFTED, ROOT
from soulsdb.dataset import steps_from
from soulsdb.questions import question, words


def read(name: str) -> str:
    return re.sub(r"\s+", " ", (ROOT / name).read_text(encoding="utf-8").replace("**", ""))


def saved(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def facts(data) -> dict:
    """Everything the texts mention, from the data and the saved results."""
    report, compared = saved("data/link_quality.json"), saved("results/compare.json")
    wrong, missed = report["submitted wrong links"], report["submitted missed links"]
    near = data.graph()
    bosses = [boss["_id"] for boss in data.bosses]
    pairs = Counter(steps_from(a, near)[b] for a, b in combinations(bosses, 2))
    schema = (ROOT / "mongo" / "schema.js").read_text(encoding="utf-8")
    attacks = Counter(kind for b in data.bosses for a in b["attacks"] for kind in a["damage_types"])
    found = next(row for row in bench() if row["nodes"] == 100_000 and row["steps"] == 6)
    listed = {item["name"] for item in data.items}
    linked = sum(bool(near[item["_id"]]) for item in data.items)
    small, middle, big = sorted({row["nodes"] for row in bench()})
    return {
        "small": small,
        "middle": middle,
        "big": big,
        "shifted": LAST_SHIFTED - FIRST_SHIFTED + 1,
        "hp": question(3).params["hp"],
        "nodes": len(near),
        "bosses": len(bosses),
        "places": len(data.places),
        "items": len(data.items),
        "asked": compared["asked"],
        "mongo": compared["mongo"],
        "neo4j": compared["neo4j"],
        "view": words(schema[schema.index("db.createView") :]),
        "pairs": pairs.total(),
        "two_steps": pairs[2],
        "gear": len(data.rewards() - listed),
        "linked": linked,
        "alone": len(data.items) - linked,
        "links": report["submitted"]["links"],
        "wrong": report["submitted"]["wrong"],
        "missed": report["submitted"]["missed"],
        "wrong_shift": wrong["shifted rows"],
        "wrong_passing": wrong["place mentioned in passing"],
        "wrong_spelling": wrong["spelling"],
        "missed_shift": missed["shifted rows"],
        "missed_spelling": missed["spelling"],
        "now": sum(len(item["place_ids"]) for item in data.items),
        "corrections": report["corrections"],
        "physical": attacks["physical"],
        "rewards": sum("item_id" in r for b in data.bosses for way in b["rewards"] for r in way["items"]),
        "lookup": found["graph_lookup_ms"],
        "find": found["find_ms"],
        "graph": found["neo4j_ms"],
    }


def bench(name: str = "results.json") -> list[dict]:
    return saved(f"bench/{name}")["rows"]


ENGLISH = """
{bosses} bosses, {places} places and {items} items
asked in {asked:,} variants
MongoDB {mongo} and Neo4j {neo4j}
at least {hp} hit points
view `links` ({view} words) that MongoDB needs for questions 11 and 12
graph with {big:,} nodes
With {small:,} and {middle:,} nodes
texts of {shifted} items
All {pairs} pairs of bosses
Half of them ({two_steps})
The other {gear}, mostly
shows {linked} of the {items} items, the other {alone} have
{wrong_shift} wrong links between items and places, {missed_shift} missing
| {wrong_passing} wrong links |
| {wrong_spelling} wrong link, {missed_spelling} missing |
Together {wrong} of the {links} links between items and places were wrong and {missed} were missing.
Now there are {now}.
two of six places with 60,000 souls
| 55 physical attacks | {physical} |
Only the {places} places with a boss
Neo4j needs {graph:.1f} ms, MongoDB with one `find` per step {find:.1f} ms and `$graphLookup` {lookup:.0f} ms
"""
POLISH = """
{bosses} bossów, {places} miejsca i {items} przedmiotów
pytań w {asked} wariantach
MongoDB {mongo} i Neo4j {neo4j}
co najmniej {hp} punktów życia
widok `links` ({view} słowa), którego MongoDB potrzebuje w pytaniach 11 i 12
Przy {small} i 10 000 węzłów
grafie o 100 000 węzłów
teksty {shifted} przedmiotów
wszystkie {pairs} par bossów
Połowę z nich ({two_steps})
Pozostałe {gear}, głównie
pokazuje {linked} ze {items} przedmiotów, a pozostałe {alone} nie
{wrong_shift} błędnych powiązań przedmiotów z miejscami, {missed_shift} brakujących
| {wrong_passing} błędnych powiązań |
| {wrong_spelling} błędne powiązanie, {missed_spelling} brakujących |
błędnych było {wrong} ze {links} powiązań przedmiotów z miejscami, a {missed} brakowało. Teraz powiązań jest {now}.
dwa z sześciu miejsc z 60 000 dusz
| 55 ataków fizycznych | {physical} |
tylko {places} miejsca, w których
"""
CHANGES = """
{wrong} of {links} links between items and places were wrong and {missed} were missing
({wrong_shift} wrong, {missed_shift} missing)
({wrong_passing} wrong)
({wrong_spelling} wrong, {missed_spelling} missing)
55 became {physical}
47 became {rewards}
Texts of {shifted} items
six places give 60,000 souls
{asked:,} variants
"""
PAGE = (
    "{bosses} bosses, {places} places and the {linked} items\nhas {items} items. The other {alone} are\n{gear} rewards"
)


@pytest.mark.parametrize(
    ("name", "sentences"),
    [("README.md", ENGLISH), ("README.pl.md", POLISH), ("CHANGELOG.md", CHANGES), ("docs/index.html", PAGE)],
)
def test_sentences_with_numbers(name, sentences, facts):
    text = read(name)
    for sentence in sentences.strip().splitlines():
        assert sentence.format(**facts) in text


def test_polish_readme_has_the_same_times(facts):
    text = read("README.pl.md")
    for value in (f"{facts['graph']:.1f}", f"{facts['find']:.1f}", f"{facts['lookup']:.0f}"):
        assert f"{value.replace('.', ',')} ms" in text


def test_benchmark_page(facts):
    text = read("bench/README.md")
    big = {row["steps"]: row for row in bench() if row["nodes"] == 100_000}
    for row in big.values():
        times = " | ".join(f"{row[key]:.2f}" for key in ("graph_lookup_ms", "find_ms", "neo4j_ms"))
        assert f"| {row['steps']} | {row['found']:,} | {times} |" in text
    assert (
        f"$graphLookup needs {facts['lookup']:.0f} ms, one find per step {facts['find']:.1f} ms "
        f"and Neo4j {facts['graph']:.1f} ms" in text
    )
    assert f"about {facts['lookup'] / facts['graph']:.0f} times as long as Neo4j" in text
    assert f"one `find` per step about {facts['find'] / facts['graph']:.0f} times as long" in text
    before = next(row for row in bench("earlier_run.json") if row["nodes"] == 100_000 and row["steps"] == 6)
    ratios = [before[key] / before["neo4j_ms"] for key in ("graph_lookup_ms", "find_ms")]
    assert f"example {before['graph_lookup_ms']:.0f} ms" in text
    assert f"{ratios[0]:.0f} and {ratios[1]:.0f} times" in text
    assert f"The game data has {facts['nodes']} nodes" in text
    assert text.count(f"{facts['big']:,} nodes") == 2
    assert f"With {facts['small']:,} and {facts['middle']:,} nodes four steps" in text
    assert f"with {facts['small']:,} nodes `$graphLookup` needs only about twice" in text
    small = next(row for row in bench() if row["nodes"] == 1_000 and row["steps"] == 6)
    assert round(small["graph_lookup_ms"] / small["neo4j_ms"]) == 2
    scan = saved("bench/no_replanning.json")[-1]
    assert scan["start_found_by"] == "NodeIndexScan"
    assert f"one step took {scan['neo4j_ms']:.1f} ms instead of {big[1]['neo4j_ms']:.1f}" in text
    settings = saved("bench/results.json")
    assert f"MongoDB {settings['mongo']} and Neo4j {settings['neo4j']}" in text
    assert f"median of {settings['timed_calls']} calls" in text


def test_data_page(facts):
    text, report = read("data/README.md"), saved("data/link_quality.json")
    for title, key in (("coursework", "submitted"), ("current rule, before corrections", "rule on repaired rows")):
        row = report[key]
        cells = (row["links"], row["right"], row["wrong"], row["missed"])
        assert f"| {title} | {' | '.join(map(str, cells))} | {row['precision']:.3f} | {row['recall']:.3f} |" in text
    for sentence in (
        "`items.jsonl` ({items}), `bosses.jsonl` ({bosses}) and `places.jsonl` ({places})",
        "| in `items.jsonl` | {now} | {now} |",
        "| shifted row | {wrong_shift} | {missed_shift} |",
        "| place mentioned in passing | {wrong_passing} | |",
        "| other spelling | {wrong_spelling} | {missed_spelling} |",
        "The list has {corrections} rows",
        "The places are the {places} places",
        "The texts of the next {shifted} items",
    ):
        assert sentence.format(**facts) in text
    assert (DATA / "link_corrections.csv").read_text(encoding="utf-8").count("\n") == facts["corrections"] + 1


def test_question_pages(facts):
    for folder, row in saved("results/compare.json")["questions"].items():
        text = read(f"questions/{folder}/README.md")
        if folder == "11_shortest_path":
            assert f"all {facts['pairs']} pairs of bosses in both directions" in text
            assert row["asked"] == 2 * facts["pairs"]
        elif row["asked"] > 1:
            assert f"Asked with {row['asked']} different values" in text
    assert f"{facts['gear']} rewards" in read("questions/07_who_gives_an_item/README.md")
    for folder in ("11_shortest_path", "12_reachable_places"):
        assert f"({facts['view']} words)" in read(f"questions/{folder}/README.md")


@pytest.mark.parametrize("name", ["README.md", "README.pl.md"])
def test_questions_named_as_shorter_are_shorter(name):
    """The sentence after the table names the documents that win (8, 9) and the paths where Neo4j wins (10, 11, 12)."""
    mongo, neo4j = (list(map(int, found.split(", "))) for found in re.findall(r"\((\d+(?:, \d+)+)\)", read(name)))
    difference = {
        int(folder[:2]): row["cypher_words"] - row["mongo_words"]
        for folder, row in saved("results/compare.json")["questions"].items()
    }
    assert (mongo, neo4j) == ([8, 9], [10, 11, 12])
    assert all(difference[number] > 0 for number in mongo)
    assert all(difference[number] < 0 for number in neo4j)
