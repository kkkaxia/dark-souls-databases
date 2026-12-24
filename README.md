<a id="readme-top"></a>

<p align="right"><b>English</b> | <a href="README.pl.md">Polski</a></p>

<img src="docs/banner.png" alt="Banner with the title and a graph of bosses, places and items with a highlighted path" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/dark-souls-databases/ci.yml?style=for-the-badge&label=tests&color=1e2648)](https://github.com/kkkaxia/dark-souls-databases/actions/workflows/ci.yml)
![MongoDB 8](https://img.shields.io/badge/mongodb-8-1e2648?style=for-the-badge)
![Neo4j 2026](https://img.shields.io/badge/neo4j-2026-1e2648?style=for-the-badge)
[![License: MIT](https://img.shields.io/badge/license-MIT-b5470f?style=for-the-badge)](LICENSE)

# Dark Souls in two databases

26 bosses, 22 places and 137 items, stored as documents in MongoDB and as a graph in Neo4j. Both get the same twelve questions, asked in 1,027 variants, and every
answer is compared with a third one computed in plain Python. There are no differences.

[Live page](https://kkkaxia.github.io/dark-souls-databases/) | [Questions](#questions) | [Longest path](#the-longest-path) | [Mistakes found](#mistakes-found-while-rewriting) | [Run it](#run-it)

<a href="https://kkkaxia.github.io/dark-souls-databases/"><img src="docs/page.gif" alt="Page with the graph: a question is chosen on the left and its answer lights up in the graph" width="100%"></a>

## Questions

The two numbers are the length of the query in words. Every page shows both queries and the answer.

| Question | MongoDB | Neo4j |
|---|---|---|
| 1. [Which items can be found in this place?](questions/01_items_of_a_place/README.md) | 25 | **20** |
| 2. [Which places have the most items?](questions/02_places_with_most_items/README.md) | **28** | 61 |
| 3. [Which enemies have at least 5000 hit points?](questions/03_strong_enemies/README.md) | **21** | 24 |
| 4. [Where do bosses give the most souls?](questions/04_souls_by_place/README.md) | **37** | 62 |
| 5. [Which kinds of damage do attacks deal?](questions/05_damage_types/README.md) | 29 | **27** |
| 6. [How many items are there of each type?](questions/06_items_by_type/README.md) | 19 | 19 |
| 7. [Which bosses give this item?](questions/07_who_gives_an_item/README.md) | **20** | 26 |
| 8. [Everything about one boss](questions/08_boss_card/README.md) | **9** | 107 |
| 9. [Rewards of a boss, grouped by the way to get them](questions/09_rewards_by_way/README.md) | **13** | 27 |
| 10. [Where else can the rewards of this boss be found?](questions/10_same_items_elsewhere/README.md) | 54 | **38** |
| 11. [What is the shortest path between two bosses?](questions/11_shortest_path/README.md) | 94 | **41** |
| 12. [Which places can be reached through shared items?](questions/12_reachable_places/README.md) | 47 | **26** |

A word is a name, a keyword or a value. Brackets, comments and the lines with parameters are not counted, and neither is the view `links` (44 words)
that MongoDB needs for questions 11 and 12.

The MongoDB query is shorter when the answer is already one document (8, 9), the Neo4j query when the answer is a path (10, 11, 12). Questions 2 and 4
rank places, and Cypher has no function for that.

All variants were asked in MongoDB 8.3.17 and Neo4j 2026.10.2.

Speed was measured on a random graph with 100,000 nodes, and the results hold only for a graph of this size. Up to three steps from the start
`$graphLookup` is faster than Neo4j, at four steps the times are close, from five steps on Neo4j is ahead. At six steps Neo4j needs 2.0 ms, MongoDB with
one `find` per step 5.2 ms and `$graphLookup` 33 ms. With 1,000 and 10,000 nodes four steps are nearly a tie too. Details are in
[`bench/`](bench/README.md).

## The longest path

A step leads from a boss to its place or reward, or from an item to a place where it can be found. All 325 pairs of bosses are connected. Half of them (164) are only two
steps apart, because most bosses give the same item, Humanity. The two farthest are Crossbreed Priscilla and Gwyn, with six steps.

Only rewards from the item list are part of these paths. The other 43, mostly weapons and armour, are each given by a single boss, so they would not make
any path shorter. The graph shows 100 of the 137 items, the other 37 have no link to a boss or a place.

<img src="docs/figures/graph.png" alt="Graph of bosses, places and items. All shortest paths from Crossbreed Priscilla to Gwyn are highlighted" width="100%">

In Cypher this question is one pattern with `ALL SHORTEST`. MongoDB returns only distances, so its query searches from both ends and keeps the nodes where
the two distances add up to six.

## Mistakes found while rewriting

| Mistake | Effect | Now |
|---|---|---|
| texts of 15 items were shifted by one row in the source list | 11 wrong links between items and places, 11 missing | texts moved back |
| a place mentioned in passing counted as the place of the item | 15 wrong links | every link compared with the text |
| "Tomb of Giants" and other spellings not recognised | 1 wrong link, 10 missing | spellings added |
| `LIMIT 5` in a ranking with a tie | two of six places with 60,000 souls shown | equal places share a rank |
| "Normal" damage counted apart from physical | 55 physical attacks | 60 |

Together 27 of the 190 links between items and places were wrong and 21 were missing. Now there are 184.

The shift can be seen in one answer: the Asylum Demon was connected with the Gaping Dragon by a key that only the dragon drops.
[`notebooks/tour.ipynb`](notebooks/tour.ipynb) follows this answer to its cause, [`data/README.md`](data/README.md) has all the numbers.

## Run it

You need Docker and Python 3.11 or newer.

```bash
git clone https://github.com/kkkaxia/dark-souls-databases.git
cd dark-souls-databases
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
docker compose up -d --wait
python -m soulsdb load
python -m soulsdb compare
python -m soulsdb ask 11 "Pinwheel" "Iron Golem"
```

`load` and `pytest -m databases` delete everything in the Neo4j database they connect to, and the database `soulsdb` in MongoDB. Use the containers from
`docker-compose.yml`, not a database with your own data.

The ports are the usual ones. To change them, set `MONGO_PORT`, `NEO4J_HTTP_PORT` and `NEO4J_BOLT_PORT` before both `docker compose` and `python`.
`docker compose down -v` removes everything.

Tests: `pytest` runs without databases, `pytest -m databases` loads both and compares all answers.

## Structure

```text
data/            facts as JSON lines, sources, corrected links
mongo/, neo4j/   schema and loading
questions/       twelve folders: two queries, the answer, a page
src/soulsdb/
  build.py, sources.py, links.py   data from the two public files
  reference.py                     the answers in plain Python
  databases.py, compare.py         loading, asking, comparing
  layout.py, figures.py, page.py   pictures and the live page
bench/           measurement on a random graph
notebooks/       one wrong answer traced to its cause
```

## Limitations

- Links between items and places come from sentences. They agree with the source, but the source was not checked against the game.
- Only the 22 places with a boss are included. An item from another area has no place here.
- The length in words depends on how a query is written. It shows a tendency, not an exact measure.

## About

Pair project for Databases for AI at Lublin University of Technology, autumn 2026. The first version is in the
[history](https://github.com/kkkaxia/dark-souls-databases/commits/main), the code was rewritten in December 2026.
Fan project, not affiliated with FromSoftware or Bandai Namco. Sources and licences of the data: [`data/README.md`](data/README.md).

Contact: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">back to top</a>)</p>
