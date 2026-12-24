"""Loads both databases and compares every answer. Run with: pytest -m databases"""

import pytest

from soulsdb.build import ROOT
from soulsdb.compare import compare
from soulsdb.databases import Mongo, Neo4j, statements, without_empty
from soulsdb.questions import all_questions, question


@pytest.fixture(scope="module")
def databases(data):
    mongo, neo4j = Mongo(), Neo4j()
    loaded = mongo.load(data), neo4j.load(data)
    yield mongo, neo4j, loaded
    mongo.close()
    neo4j.close()


@pytest.mark.databases
def test_everything_is_loaded(databases):
    in_mongo, in_neo4j = databases[2]
    assert in_mongo == {"places": 22, "items": 137, "bosses": 26, "links": 185}
    assert {name: in_neo4j[name] for name in ("Place", "Item", "Boss")} == {"Place": 22, "Item": 137, "Boss": 26}
    assert {name: in_neo4j[name] for name in ("FOUND_IN", "GIVES", "FOUGHT_IN")} == {
        "FOUND_IN": 184,
        "GIVES": 94,
        "FOUGHT_IN": 26,
    }


@pytest.mark.databases
def test_all_answers_agree(databases, data):
    result = compare(data, *databases[:2], all_questions())
    assert result["asked"] == 1027
    assert result["different"] == 0


@pytest.mark.databases
def test_rewards_outside_the_item_list_are_found_in_both_databases(databases):
    expected = [{"boss": "Bell Gargoyles", "place": "Undead Parish", "how": "chance"}]
    for database in databases[:2]:
        assert database.ask(question(7), {"item": "Gargoyle Helm"}) == expected


@pytest.mark.databases
def test_the_comparison_notices_one_missing_link(databases, data):
    links = {(i["_id"], place) for i in data.items for place in i["place_ids"]}
    other = data.with_item_places(links - {("item_blue_titanite_chunk", "place_kiln_of_the_first_flame")})
    for number in (1, 2, 11):
        assert compare(other, *databases[:2], [question(number)])["different"] > 0


@pytest.mark.databases
def test_mongodb_refuses_a_document_with_an_unknown_field(databases):
    from pymongo.errors import WriteError

    with pytest.raises(WriteError):
        databases[0].db.items.insert_one(
            {"_id": "item_x", "name": "x", "type": "x", "place_ids": [], "boss_ids": [], "description": "text"}
        )


def test_statements_and_empty_values():
    assert statements("CREATE (a);\n\nMATCH (b)\nRETURN b;\n") == ["CREATE (a)", "MATCH (b)\nRETURN b"]
    assert len(statements((ROOT / "neo4j" / "load.cypher").read_text(encoding="utf-8"))) == 6
    assert without_empty([{"a": None, "b": [{"c": None, "d": 0}]}]) == [{"b": [{"d": 0}]}]
