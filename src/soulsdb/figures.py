"""Pictures for the README, made from the data."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from soulsdb import style as kz
from soulsdb.build import ROOT
from soulsdb.dataset import Dataset
from soulsdb.layout import Point, positions
from soulsdb.reference import shortest_path

DOCS = ROOT / "docs"
PLACE, BOSS, ITEM = kz.SERIES[0], kz.SERIES[1], kz.SERIES[2]


def short(name: str) -> str:
    """Names that would not fit next to their node."""
    return {
        "Dragon Slayer Ornstein & Executioner Smough": "Ornstein & Smough",
        "The Duke's Archives & Crystal Cave": "Duke's Archives",
        "Northern Undead Asylum (Revisited)": "Undead Asylum, 2nd visit",
        "Northern Undead Asylum": "Undead Asylum",
        "Oolacile Township Colosseum": "Oolacile Colosseum",
    }.get(name, name)


def draw_graph(ax, data: Dataset, levels: list[dict], *, labels: bool = True) -> None:
    """The whole graph in grey, the nodes and links on the shortest paths in colour."""
    at, names = positions(data), data.names()
    step = {name: level["step"] for level in levels for name in level["names"]}
    links = [(a, b) for a, b in data.relationships()]
    lit = [(a, b) for a, b in links if abs(step.get(names[a], -9) - step.get(names[b], 9)) == 1]
    ax.add_collection(LineCollection([(at[a], at[b]) for a, b in links], colors=kz.GRID, linewidths=0.6, zorder=1))
    ax.add_collection(LineCollection([(at[a], at[b]) for a, b in lit], colors=kz.INK, linewidths=1.3, zorder=2))

    for group, color, marker, size in (
        (data.items, ITEM, "o", 26),
        (data.places, PLACE, "o", 80),
        (data.bosses, BOSS, "s", 52),
    ):
        nodes = [d for d in group if d["_id"] in at]
        for chosen, zorder in ((False, 3), (True, 5)):
            part = [d for d in nodes if (d["name"] in step) == chosen]
            x, y = zip(*(at[d["_id"]] for d in part), strict=True) if part else ((), ())
            ax.scatter(
                x, y, s=size * (1.7 if chosen else 1), marker=marker, zorder=zorder, linewidths=1.2,
                facecolor=color if chosen else kz.PAPER, edgecolor=color,
            )  # fmt: skip
    if labels:
        _label(ax, data, at, step)
    ax.set_aspect("auto")
    ax.set_xlim(-1.62, 1.62)
    ax.set_ylim(-1.06, 1.06)
    ax.axis("off")


def _label(ax, data: Dataset, at: dict, step: dict[str, int]) -> None:
    bosses = {b["_id"]: b["name"] for b in data.bosses}
    for place in data.places:
        x, y = at[place["_id"]]
        side = 1 if x > 0 else -1
        align = "left" if side > 0 else "right"
        chosen = place["name"] in step
        ax.text(
            x + side * 0.125, y + 0.028, short(place["name"]), ha=align, va="center", fontsize=10,
            fontweight="semibold", color=PLACE if chosen else kz.MUTED,
        )  # fmt: skip
        given = [short(bosses[b]) for b in place["boss_ids"]]
        chosen = any(bosses[b] in step for b in place["boss_ids"])
        ax.text(
            x + side * 0.125, y - 0.030, ", ".join(given), ha=align, va="center", fontsize=9,
            color=kz.ACCENT if chosen else kz.MUTED,
        )  # fmt: skip
    lit = [item for item in data.items if item["name"] in step]
    taken = [at[item["_id"]] for item in lit]
    for item in lit:
        x, y = _free_spot(item["name"], at[item["_id"]], [*at.values(), *taken])
        taken.append((x, y))
        ax.text(
            x, y, item["name"], ha="center", va="center", fontsize=9.5, fontweight="semibold", color=ITEM, zorder=6,
            bbox=dict(facecolor=kz.PAPER, edgecolor="none", alpha=0.85, pad=0.6),
        )  # fmt: skip


def _free_spot(text: str, node: Point, others: list[Point]) -> Point:
    """Below, above, right or left of the node, whichever covers the fewest other nodes."""
    half = 0.0135 * len(text)
    x, y = node
    spots = [(x, y - 0.06), (x, y + 0.06), (x + half + 0.035, y), (x - half - 0.035, y)]

    def covered(spot: Point) -> int:
        return sum(abs(a - spot[0]) < half + 0.02 and abs(b - spot[1]) < 0.045 for a, b in others)

    return min(spots, key=covered)


def graph_picture(data: Dataset, path: Path) -> None:
    kz.use()
    start, end = "Crossbreed Priscilla", "Gwyn, Lord of Cinder"
    levels = shortest_path(data, start, end)
    fig, ax = plt.subplots(figsize=(10.8, 8.4))
    draw_graph(ax, data, levels)
    for x, marker, color, text in ((-1.6, "s", BOSS, "boss"), (-1.40, "o", PLACE, "place"), (-1.19, "o", ITEM, "item")):
        ax.scatter([x], [1.045], marker=marker, color=color, s=50, clip_on=False)
        ax.text(x + 0.035, 1.045, text, va="center", fontsize=10, color=kz.INK)
    shown = sum(bool(item["place_ids"] or item["boss_ids"]) for item in data.items)
    note = (
        f"All shortest paths. The graph has {len(data.bosses)} bosses, {len(data.places)} places "
        f"and {shown} of {len(data.items)} items, the others have no link"
    )
    kz.title(ax, f"The two bosses farthest apart: {len(levels) - 1} steps from Priscilla to Gwyn", note)
    kz.save(fig, path)


def banner_picture(data: Dataset, path: Path) -> None:
    kz.use()
    fig, ax = plt.subplots(figsize=(8.75, 5))
    draw_graph(ax, data, shortest_path(data, "Crossbreed Priscilla", "Gwyn, Lord of Cinder"), labels=False)
    ax.set_xlim(-1.15, 1.15)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.1)
    plt.close(fig)


def draw_all() -> list[Path]:
    data = Dataset.read()
    figures = DOCS / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    graph_picture(data, figures / "graph.png")
    banner_picture(data, figures / "banner_graph.png")
    return sorted(figures.glob("*.png"))
