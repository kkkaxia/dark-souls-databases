import pytest

from soulsdb.dataset import Dataset


@pytest.fixture(scope="session")
def data() -> Dataset:
    return Dataset.read()


@pytest.fixture
def small() -> Dataset:
    """Three bosses in three places in a row: hill - rope - cave - lamp - lake. The crown is only given by the king."""

    def boss(name, place, souls, *items):
        return {
            "_id": f"boss_{name}",
            "name": name,
            "optional": False,
            "dlc": False,
            "place": {"_id": f"place_{place}", "name": place},
            "souls": {"ng": souls, "ng_plus": souls, "ng_plus_2": souls},
            "enemies": [{"name": name, "hp_ng": souls}],
            "attacks": [{"name": "hit", "damage_types": ["fire", "physical"]}],
            "rewards": [{"how": "defeat", "items": [{"name": i, "item_id": f"item_{i}"} for i in items]}],
        }

    def item(name, places, bosses):
        return {
            "_id": f"item_{name}",
            "name": name,
            "type": "tool",
            "place_ids": [f"place_{p}" for p in places],
            "boss_ids": [f"boss_{b}" for b in bosses],
        }

    def place(name, items, bosses):
        return {
            "_id": f"place_{name}",
            "name": name,
            "item_ids": [f"item_{i}" for i in items],
            "boss_ids": [f"boss_{b}" for b in bosses],
        }

    return Dataset(
        items=[item("rope", ["hill", "cave"], []), item("lamp", ["cave", "lake"], []), item("crown", [], ["king"])],
        bosses=[boss("king", "hill", 100, "crown"), boss("troll", "cave", 100), boss("witch", "lake", 300)],
        places=[
            place("hill", ["rope"], ["king"]),
            place("cave", ["rope", "lamp"], ["troll"]),
            place("lake", ["lamp"], ["witch"]),
        ],
    )
