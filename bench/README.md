# How many nodes are within k steps?

The game data has 185 nodes, too few to measure anything. Here both databases get the same random graph with 100,000 nodes and four neighbours per node
on average. MongoDB is asked in two ways: with one `$graphLookup`, and with one plain `find` for every step, where Python remembers the nodes seen so far.

<img src="figure.png" alt="Time for one to six steps on a logarithmic scale. At six steps $graphLookup needs 33 ms, one find per step 5.2 ms and Neo4j 2.0 ms" width="100%">

| Steps | Nodes found | `$graphLookup`, ms | `find` per step, ms | Neo4j, ms |
|---|---|---|---|---|
| 1 | 5 | 0.30 | 0.25 | 0.80 |
| 2 | 22 | 0.34 | 0.48 | 0.78 |
| 3 | 90 | 0.47 | 0.79 | 0.82 |
| 4 | 378 | 1.05 | 1.22 | 0.84 |
| 5 | 1,458 | 4.11 | 3.48 | 1.25 |
| 6 | 5,589 | 33.45 | 5.19 | 1.99 |

Up to three steps `$graphLookup` is faster than Neo4j, at four steps the times are close, and from five steps on Neo4j is ahead. At six steps
`$graphLookup` needs about 17 times as long as Neo4j, one `find` per step about 3 times as long. So most of the difference comes from `$graphLookup`
and not from MongoDB as such.

This order belongs to the graph with 100,000 nodes. With 1,000 and 10,000 nodes four steps are close to a tie as well, and with 1,000 nodes
`$graphLookup` needs only about twice as long as Neo4j at six steps. All times are in `results.json`.

An earlier run of the same script (`earlier_run.json`) was slower for all three, for example 40 ms for `$graphLookup` at six steps, but the ratios were
nearly the same: 15 and 3 times. Differences of a few tenths of a millisecond are within noise.

## How it was measured

- MongoDB 8.3.17 and Neo4j 2026.10.2 in Docker on an Apple M5, Neo4j with 512 MB heap and 128 MB page cache, MongoDB with 256 MB cache.
- 20 rounds of all queries to warm up. Then ten start nodes, one round that is not counted and five timed rounds. The table shows the median of 50 calls,
  measured in Python, so it includes the connection. One `find` per step connects once for every step.
- Every count is compared with a breadth-first search in plain Python.
- Both databases find the start through an index, and the script checks this in the plan of Neo4j.

The plan is checked because it was once wrong. Right after loading, Neo4j read the whole index to find the start (`NodeIndexScan`), and one step took 9.4 ms
instead of 0.8. The script therefore calls `db.prepareForReplanning()` after loading. `python bench/run.py --no-replanning` leaves the call out, its
result is in `no_replanning.json`. The plan depends on the state of the database: in another check on the same computer it was right without the call.

```bash
docker compose up -d --wait
python bench/run.py
```
