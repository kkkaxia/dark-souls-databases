"""Positions for the picture and for the page: places on two arcs, bosses outside, items inside."""

from __future__ import annotations

import numpy as np

from soulsdb.dataset import Dataset, steps_from

Point = tuple[float, float]
WIDTH, HEIGHT = 1.0, 1.0  # half of the width and of the height taken by the places


def arcs(count: int) -> np.ndarray:
    """Points clockwise from the top right, at even heights, so that labels next to them never overlap."""
    right = (count + 1) // 2
    height = [np.linspace(0.95, -0.95, right), np.linspace(-0.95, 0.95, count - right)]
    points = [
        np.c_[side * WIDTH * np.sqrt(1 - (0.93 * y) ** 2), y * HEIGHT] for side, y in zip((1, -1), height, strict=True)
    ]
    return np.vstack(points)


def shared_items(data: Dataset) -> np.ndarray:
    """How strongly two places are connected: an item found in few places counts more."""
    order = {place["_id"]: i for i, place in enumerate(data.places)}
    weight = np.zeros((len(order), len(order)))
    for item in data.items:
        found = [order[p] for p in item["place_ids"]]
        for a in found:
            for b in found:
                if a != b:
                    weight[a, b] += 1 / len(found)
    return weight


def order_places(weight: np.ndarray, spots: np.ndarray) -> list[int]:
    """Swaps pairs of places as long as that shortens the connections between them."""
    distance = np.linalg.norm(spots[:, None] - spots[None], axis=2)
    order = np.arange(len(spots))

    def cost(o: np.ndarray) -> float:
        return float((weight[np.ix_(o, o)] * distance).sum())

    best, improved = cost(order), True
    while improved:
        improved = False
        for i in range(len(order)):
            for j in range(i + 1, len(order)):
                order[[i, j]] = order[[j, i]]
                if (now := cost(order)) < best - 1e-9:
                    best, improved = now, True
                else:
                    order[[i, j]] = order[[j, i]]
    return [int(i) for i in order]


def positions(data: Dataset) -> dict[str, Point]:
    """Every node that is connected to a place or a boss. Items without any link are left out."""
    spots = arcs(len(data.places))
    place = {}
    for spot, index in zip(spots, order_places(shared_items(data), spots), strict=True):
        place[data.places[index]["_id"]] = spot

    boss = {}
    for p in data.places:
        x, y = place[p["_id"]]
        for i, boss_id in enumerate(p["boss_ids"]):
            shift = i - (len(p["boss_ids"]) - 1) / 2
            boss[boss_id] = np.array([x + np.sign(x) * 0.085, y - 0.06 * shift])

    fixed = place | boss
    near = data.graph()
    items = [i["_id"] for i in data.items if near[i["_id"]]]
    points = _spread(items, near, fixed)
    return {node: (round(float(x), 4), round(float(y), 4)) for node, (x, y) in (fixed | points).items()}


def _spread(items: list[str], near: dict[str, set[str]], fixed: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    """Items are pulled to the middle of their neighbours and pushed away from each other."""
    rng = np.random.default_rng(3)
    goal = np.array([np.mean([fixed[n] for n in sorted(near[item])], axis=0) for item in items])
    goal *= 0.80
    others = np.array(list(fixed.values()))
    points = goal + rng.normal(0, 0.02, goal.shape)
    for step in np.linspace(1, 0.1, 400):
        push = _push(points, points, 0.115) + _push(points, others, 0.10)
        points += step * (0.10 * (goal - points) + push)
        reach = np.hypot(points[:, 0] / 0.86, points[:, 1] / 0.93)
        points /= np.maximum(reach, 1)[:, None]
    return dict(zip(items, points, strict=True))


def _push(points: np.ndarray, others: np.ndarray, radius: float) -> np.ndarray:
    gap = points[:, None] - others[None]
    distance = np.linalg.norm(gap, axis=2)
    force = np.where((distance > 0) & (distance < radius), (radius - distance) / np.maximum(distance, 1e-6), 0)
    return 0.4 * (gap * force[..., None]).sum(axis=1)


def farthest_bosses(data: Dataset) -> tuple[str, str, int]:
    """Names of the two bosses with the longest shortest path, and its length."""
    near, names = data.graph(), data.names()
    bosses = [b["_id"] for b in data.bosses]
    steps, a, b = max((steps_from(a, near)[b], a, b) for a in bosses for b in bosses if a < b)
    return names[a], names[b], steps
