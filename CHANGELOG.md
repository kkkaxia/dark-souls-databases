# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/).

## [1.0.0] - 2026-12-24

### Changed

- Two separate projects, one for MongoDB and one for Neo4j, became one package, `soulsdb`, with one set of data for both.
- Twelve questions are asked in both databases. A third answer, in plain Python, decides whether they are right.
- The data contains only names, types, numbers and links. Descriptions from the game and the wiki are no longer copied.
- Enemies and attacks are nodes in Neo4j. Before, a boss had only their number.

### Fixed

- 27 of 190 links between items and places were wrong and 21 were missing. Texts of 15 items belonged to the item one row higher, a mistake in the
  source list (11 wrong, 11 missing). Places mentioned in passing were counted (15 wrong). Some spellings were not recognised (1 wrong, 10 missing).
- The Asylum Demon was connected with the Gaping Dragon through the Blighttown Key. That answer had nine bosses, now it has eight.
- `LIMIT 5` cut a tie: six places give 60,000 souls and only two were shown. Equal places now share a rank.
- Five attacks with "Normal" damage were counted apart from physical damage: 55 became 60.
- Three more boss rewards are recognised as items from the list, for example "Key to the Depths" and "Key to Depths". 47 became 50.

### Added

- `soulsdb compare`: 1,027 variants of the questions in both databases, no differences.
- `soulsdb ask` explains a name or a number that makes no sense.
- A page with the graph, a measurement on a random graph and a notebook.
- Tests without databases, and tests with both databases in CI.
- README in English and Polish.

## [0.2.0] - 2026-12-04

- The same data as a graph in Neo4j: 208 nodes, 449 relationships, 14 questions.

## [0.1.0] - 2026-11-24

- Three collections in MongoDB and 13 queries.
