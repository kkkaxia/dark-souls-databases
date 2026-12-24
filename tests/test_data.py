"""The files in data/ agree with each other, and the rules that made them work on small examples."""

import csv
import hashlib
import json

import pytest

from soulsdb import jsliteral
from soulsdb.build import DATA, build_rewards, damage_types, given, item_name, realigned
from soulsdb.links import PlaceFinder, quality


def test_sizes(data):
    assert (len(data.items), len(data.bosses), len(data.places)) == (137, 26, 22)
    assert sum(len(i["place_ids"]) for i in data.items) == 184
    assert sum("item_id" in item for b in data.bosses for way in b["rewards"] for item in way["items"]) == 50


def test_every_link_is_stored_the_same_on_both_sides(data):
    from_items = {(i["_id"], p) for i in data.items for p in i["place_ids"]}
    from_places = {(i, p["_id"]) for p in data.places for i in p["item_ids"]}
    assert from_items == from_places
    assert {(b, i["_id"]) for i in data.items for b in i["boss_ids"]} == {
        (b["_id"], i) for b in data.bosses for i in given(b)
    }
    assert {(b, p["_id"]) for p in data.places for b in p["boss_ids"]} == {
        (b["_id"], b["place"]["_id"]) for b in data.bosses
    }


def test_collections_are_the_ones_the_build_wrote():
    for line in (DATA / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        checksum, name = line.split()
        text = (DATA / name).read_text(encoding="utf-8")
        assert hashlib.sha256(text.encode()).hexdigest() == checksum, name


def test_only_facts_are_published(data):
    assert {key for item in data.items for key in item} == {"_id", "name", "type", "place_ids", "boss_ids"}
    longest = max(len(line) for name in ("items", "places") for line in (DATA / f"{name}.jsonl").open(encoding="utf-8"))
    assert longest < 2000


def read_links(name):
    with (DATA / name).open(encoding="utf-8", newline="") as file:
        return {(row["item"], row["place"]) for row in csv.DictReader(file)}


def test_quality_of_the_submitted_links(data):
    """The numbers of link_quality.json that can be counted again without the two sources."""
    report = json.loads((DATA / "link_quality.json").read_text(encoding="utf-8"))
    submitted, corrections = read_links("submitted_links.csv"), read_links("link_corrections.csv")
    checked = {(item["_id"], place) for item in data.items for place in item["place_ids"]}
    assert report["submitted"] == quality(submitted, checked)
    assert report["rule on repaired rows"] == quality(checked | corrections, checked)
    assert report["corrections"] == len(corrections) == 16
    for row in (report[name] for name in ("submitted", "rule on shifted rows", "rule on repaired rows")):
        assert row["right"] + row["wrong"] == row["links"]
        assert row["right"] + row["missed"] == len(checked)
        assert row["precision"] == round(row["right"] / row["links"], 3)
        assert row["recall"] == round(row["right"] / len(checked), 3)
    causes = report["submitted wrong links"]
    assert causes == {"shifted rows": 11, "place mentioned in passing": 15, "spelling": 1}
    assert causes["place mentioned in passing"] == len(submitted & corrections)
    assert sum(causes.values()) == len(submitted - checked)
    assert report["submitted missed links"] == {"shifted rows": 11, "spelling": 10}
    assert sum(report["submitted missed links"].values()) == len(checked - submitted)


def test_quality_counts():
    found, checked = {("a", "x"), ("b", "x")}, {("a", "x"), ("c", "x"), ("d", "x")}
    assert quality(found, checked) == {
        "links": 2,
        "right": 1,
        "wrong": 1,
        "missed": 2,
        "precision": 0.5,
        "recall": 0.333,
    }


def test_longer_place_names_win():
    find = PlaceFinder(["Undead Burg", "Lower Undead Burg", "The Depths", "The Abyss"])
    assert find(["Sold in Lower Undead Burg."]) == {"Lower Undead Burg"}
    assert find(["Dropped by slimes in the Depths, reached from Undead Burg."]) == {"The Depths", "Undead Burg"}
    assert find(["Dropped by Knight Artorias of the Abyss."]) == set()


def test_texts_go_back_to_their_items():
    rows = [{"name": str(i), "where": [f"text {i if i < 6 else i - 1}"]} for i in range(6)]
    rows += [{"name": str(i), "where": [f"text of {i - 1}"]} for i in range(6, 21)]
    rows += [{"name": "21", "where": ["text of 21"]}]
    fixed = realigned(rows)
    assert fixed[6]["where"] == ["text of 6"]
    assert fixed[19]["where"] == ["text of 19"]
    assert fixed[20]["where"] == []  # overwritten in the source
    assert fixed[21]["where"] == ["text of 21"]


def test_names_and_damage_types():
    assert item_name("LARGE SOUL OF A PROUD KNIGHTs") == "Large Soul of a Proud Knight"
    assert item_name("HUMANITY (ITEM)") == "Humanity"
    assert damage_types(["Normal", "Heavy Physical", "Fire (small)"]) == ["fire", "physical"]


def test_rewards_are_grouped_by_the_way_to_get_them():
    boss = {
        "name": "X",
        "rewards": {
            "items": [
                {"condition": "Guaranteed drop upon defeat.", "items": ["Humanity (x4)"]},
                {"condition": "Obtained by severing the tail.", "items": ["Axe"]},
            ]
        },
    }
    assert build_rewards(boss, {"humanity": "item_humanity"}) == [
        {"how": "defeat", "items": [{"name": "Humanity", "item_id": "item_humanity"}]},
        {"how": "tail", "items": [{"name": "Axe"}]},
    ]


def test_javascript_literals():
    code = 'const a = 3;\nconst b = { "x": [1, a, -2.5], y: true, }; // note\nf({ n: $x }, "it\'s")'
    assert jsliteral.constant(code, "b", {"a": 3}) == {"x": [1, 3, -2.5], "y": True}
    assert jsliteral.arguments(code, code.index("f(") + 2, {"$x": 7}) == [{"n": 7}, "it's"]
    with pytest.raises(jsliteral.LiteralError, match="line 1"):
        jsliteral.parse("[1, now()]")
