"""Plain Python is what the databases are checked against, so it is checked by hand on a tiny example."""

import csv

from soulsdb import reference
from soulsdb.build import DATA
from soulsdb.layout import farthest_bosses
from soulsdb.questions import question


def test_path_through_two_places(small):
    levels = reference.shortest_path(small, "king", "witch")
    assert [level["names"] for level in levels] == [
        ["king"],
        ["hill"],
        ["rope"],
        ["cave"],
        ["lamp"],
        ["lake"],
        ["witch"],
    ]


def test_hops_are_counted_between_places(small):
    assert reference.reachable_places(small, "hill") == [{"place": "cave", "hops": 1}, {"place": "lake", "hops": 2}]


def test_no_path_gives_an_empty_answer(small):
    alone = small.with_item_places([])
    assert reference.shortest_path(alone, "king", "witch") == []
    assert reference.reachable_places(alone, "hill") == []


def test_a_tie_is_never_cut(small):
    rows = reference.souls_by_place(small, top=2)
    assert [(row["place"], row["rank"]) for row in rows] == [("lake", 1), ("cave", 2), ("hill", 2)]


def test_attack_with_two_kinds_of_damage_counts_for_both(small):
    assert reference.damage_types(small) == [
        {"damage": "fire", "attacks": 3, "bosses": 3},
        {"damage": "physical", "attacks": 3, "bosses": 3},
    ]


def test_priscilla_and_gwyn_are_farthest_apart(data):
    assert farthest_bosses(data) == ("Crossbreed Priscilla", "Gwyn, Lord of Cinder", 6)


def test_all_bosses_are_connected_and_half_of_the_pairs_are_two_steps_apart(data):
    paths = [question(11).expected(data, pair) for pair in question(11).variants(data)]
    assert len(paths) == 325
    assert all(paths)
    assert sum(len(path) == 3 for path in paths) == 164


def test_limit_five_hid_four_places_with_60000_souls(data):
    tied = [row["place"] for row in reference.souls_by_place(data, top=5) if row["souls"] == 60_000]
    assert len(tied) == 6


def test_shifted_rows_linked_the_asylum_demon_to_the_gaping_dragon(data):
    with (DATA / "submitted_links.csv").open(encoding="utf-8", newline="") as file:
        submitted = data.with_item_places((row["item"], row["place"]) for row in csv.DictReader(file))
    before = {row["boss"] for row in reference.same_items_elsewhere(submitted, "Gaping Dragon")}
    after = {row["boss"] for row in reference.same_items_elsewhere(data, "Gaping Dragon")}
    assert (len(before), len(after)) == (9, 8)
    assert before - after == {"Asylum Demon"}
    # LIMIT 5 showed one of the four places with 12 items.
    assert sum(row["items"] == 12 for row in reference.places_with_most_items(submitted, top=5)) == 4
