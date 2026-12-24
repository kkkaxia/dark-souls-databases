"""Saved answers, pages, pictures and the website must follow from the data and the queries."""

import json
import re

import pytest

from soulsdb.build import ROOT
from soulsdb.page import page_data
from soulsdb.questions import all_questions, question, words

RESULT = json.loads((ROOT / "results" / "compare.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("question", all_questions(), ids=lambda q: q.folder.name)
def test_saved_answer_and_page_are_current(question, data):
    saved = json.loads((question.folder / "answer.json").read_text(encoding="utf-8"))
    assert saved == {"params": question.params, "rows": question.expected(data)}
    page = (question.folder / "README.md").read_text(encoding="utf-8")
    assert question.mongo.strip() in page
    assert question.cypher.strip() in page
    row = RESULT["questions"][question.folder.name]
    assert (row["mongo_words"], row["cypher_words"]) == (words(question.mongo), words(question.cypher))
    assert row["asked"] == row["mongo_same"] == row["neo4j_same"] == len(list(question.variants(data)))
    assert f"{row['mongo_words']} words, [`mongo.js`]" in page
    assert f"{row['cypher_words']} words, [`neo4j.cypher`]" in page


@pytest.mark.parametrize("name", ["README.md", "README.pl.md"])
def test_readme_shows_the_measured_lengths(name):
    text = (ROOT / name).read_text(encoding="utf-8").replace("**", "")
    for folder, row in RESULT["questions"].items():
        assert re.search(
            rf"\| {int(folder[:2])}\. \[[^]]+\]\(questions/{folder}/README\.md\) "
            rf"\| {row['mongo_words']} \| {row['cypher_words']} \|",
            text,
        )


@pytest.mark.parametrize("question", all_questions(), ids=lambda q: q.folder.name)
def test_page_shows_the_saved_answer(question):
    answer = json.loads((question.folder / "answer.json").read_text(encoding="utf-8"))["rows"]
    page = (question.folder / "README.md").read_text(encoding="utf-8").split("## Answer\n")[1]
    if "```json" in page:
        assert [json.loads(re.search(r"```json\n(.*?)```", page, re.S)[1])] == answer
        return
    header, _, *rows = [line for line in page.splitlines() if line.startswith("|")]
    assert header == f"| {' | '.join(answer[0])} |"
    assert rows == [f"| {' | '.join(cell(value) for value in row.values())} |" for row in answer]


def cell(value) -> str:
    if isinstance(value, list):
        return ", ".join(value)
    return f"{value:,}" if isinstance(value, int) else value


@pytest.mark.parametrize(
    ("number", "values", "message"),
    [
        (11, ["Pinwheel", "Pinwheel"], "two different bosses"),
        (11, ["Pinwheel", "Nobody"], "no boss 'Nobody'"),
        (3, ["abc"], "whole number"),
        (3, ["-1"], "whole number"),
        (7, ["gargoyle helm"], "Similar names: Gargoyle Helm"),
        (5, ["fire"], "takes these values: none"),
    ],
)
def test_a_wrong_value_is_explained(number, values, message, data):
    with pytest.raises(SystemExit, match=message):
        question(number).with_values(values, data)


def test_values_replace_the_example(data):
    assert question(3).with_values(["7000"], data) == {"hp": 7000}
    assert question(7).with_values(["Gargoyle Helm"], data) == {"item": "Gargoyle Helm"}
    assert question(11).with_values(["Pinwheel"], data) == {"start": "Pinwheel", "end": "Gwyn, Lord of Cinder"}


def test_variants_leave_nothing_out(data):
    assert len(list(question(7).variants(data))) == 137 + 43
    assert len(list(question(11).variants(data))) == 26 * 25  # both directions
    assert {0, 1 + max(e.get("hp_ng", 0) for b in data.bosses for e in b["enemies"])} <= {
        variant["hp"] for variant in question(3).variants(data)
    }


def test_both_queries_use_the_same_parameters():
    for asked in all_questions():
        assert set(re.findall(r"\$(\w+)", asked.cypher)) == set(asked.params)


def test_words_ignore_comments_brackets_and_parameters():
    assert words("const x = 1;\ndb.a.find({ name: x }); // comment") == 3
    assert words("MATCH (a:B {c: $d}) // comment\nRETURN a") == 7


def test_website_lights_only_the_links_of_the_answer(data):
    """Counted again from the rows. It is not enough that both ends of a link are highlighted."""
    page = page_data(data)
    names = [node[0] for node in page["nodes"]]
    lit = {
        shown["title"]: {
            key: {frozenset(names[node] for node in page["links"][i]) for i in answer["links"]}
            for key, answer in shown["answers"].items()
        }
        for shown in page["questions"]
    }
    for boss, links in lit["Rewards of a boss found elsewhere"].items():
        rows = question(10).expected(data, {"boss": boss})
        steps = [{(boss, i), (i, row["place"]), (row["boss"], row["place"])} for row in rows for i in row["items"]]
        assert links == {frozenset(step) for part in steps for step in part}
    for key, links in lit["Shortest path between two bosses"].items():
        rows = question(11).expected(data, dict(zip(("start", "end"), key.split("|"), strict=True)))
        step = {name: row["step"] for row in rows for name in row["names"]}
        assert all(abs(step[a] - step[b]) == 1 for a, b in links)
    for place, links in lit["Items found in a place"].items():
        assert links == {frozenset((row["item"], place)) for row in question(1).expected(data, {"place": place})}
    for item, links in lit["Bosses that give an item"].items():
        assert links == {frozenset((row["boss"], item)) for row in question(7).expected(data, {"item": item})}
    items_of = {place["name"]: set(place["item_ids"]) for place in data.places}
    ids = {item["name"]: item["_id"] for item in data.items}
    for start, links in lit["Places linked by shared items"].items():
        first_hop = [r["place"] for r in question(12).expected(data, {"place": start}) if r["hops"] == 1]
        assert links == {
            frozenset((name, place))
            for name in ids
            for place in (start, *first_hop)
            if ids[name] in items_of[start] & items_of[place]
        }


def test_website_shows_the_current_answers(data):
    code = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    shown = json.loads(re.search(r"^const DATA = (.*);$", code, re.M)[1])
    expected = json.loads(json.dumps(page_data(data)))
    assert shown["questions"] == expected["questions"]
    assert shown["links"] == expected["links"]
    assert [node[:3] for node in shown["nodes"]] == [node[:3] for node in expected["nodes"]]
    assert not re.search(r'(?:src|href)="https?://(?!github\.com/kkkaxia)|url\(', code)


def test_benchmark_supports_its_text():
    for name in ("results.json", "earlier_run.json"):
        rows = json.loads((ROOT / "bench" / name).read_text(encoding="utf-8"))["rows"]
        for row in rows:
            if row["nodes"] == 100_000 and row["steps"] <= 3:
                assert row["graph_lookup_ms"] < row["neo4j_ms"]
            if row["nodes"] == 100_000 and row["steps"] >= 5:
                assert row["neo4j_ms"] < row["find_ms"] < row["graph_lookup_ms"]
            if row["nodes"] < 100_000 and row["steps"] == 4:
                assert abs(row["graph_lookup_ms"] - row["neo4j_ms"]) < 0.5
