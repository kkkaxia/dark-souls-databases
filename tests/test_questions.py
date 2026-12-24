"""Saved answers, pages, pictures and the website must follow from the data and the queries."""

import json
import re

import pytest

from soulsdb.build import ROOT
from soulsdb.page import page_data
from soulsdb.questions import all_questions, words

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
            rf"\(questions/{folder}/README\.md\) \| {row['mongo_words']} \| {row['cypher_words']} \|", text
        )
    assert str(RESULT["asked"]) in text


def test_both_queries_use_the_same_parameters():
    for question in all_questions():
        assert set(re.findall(r"\$(\w+)", question.cypher)) == set(question.params)


def test_words_ignore_comments_brackets_and_parameters():
    assert words("const x = 1;\ndb.a.find({ name: x }); // comment") == 3
    assert words("MATCH (a:B {c: $d}) // comment\nRETURN a") == 7


def test_website_shows_the_current_answers(data):
    code = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    shown = json.loads(re.search(r"^const DATA = (.*);$", code, re.M)[1])
    expected = json.loads(json.dumps(page_data(data)))
    assert shown["questions"] == expected["questions"]
    assert shown["links"] == expected["links"]
    assert [node[:3] for node in shown["nodes"]] == [node[:3] for node in expected["nodes"]]
    assert not re.search(r'(?:src|href)="https?://(?!github\.com/kkkaxia)|url\(', code)


def test_benchmark_supports_its_title():
    rows = json.loads((ROOT / "bench" / "results.json").read_text(encoding="utf-8"))["rows"]
    for row in rows:
        if row["nodes"] == 100_000:
            assert (row["mongo_ms"] < row["neo4j_ms"]) == (row["steps"] <= 3)
