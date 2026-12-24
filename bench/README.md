# How many nodes are within k steps?

The game data has 185 nodes, too few to measure anything. Here both databases get the same random graph with 100,000 nodes and four neighbours per node
on average.

<img src="figure.png" alt="Time of the query for one to six steps: MongoDB rises from 0.3 to 38 milliseconds, Neo4j from 0.7 to 2.7" width="100%">

| Steps | Nodes found | MongoDB, ms | Neo4j, ms |
|---|---|---|---|
| 1 | 5 | 0.30 | 0.74 |
| 2 | 22 | 0.35 | 0.76 |
| 3 | 90 | 0.48 | 0.75 |
| 4 | 378 | 1.04 | 0.79 |
| 5 | 1,458 | 3.49 | 1.23 |
| 6 | 5,589 | 38.08 | 2.67 |

MongoDB answers short questions faster. From four steps on Neo4j is ahead, and at six steps the difference is about 14 times. An earlier run gave 10 times
(`earlier_run.json`), so only the order of magnitude can be trusted. The size of the graph matters less than the number of nodes found: `results.json`
also has the times for 1,000 and 10,000 nodes.

## How it was measured

- MongoDB 8.3.17 and Neo4j 2026.10.2 in Docker on an Apple M5, Neo4j with 512 MB heap and 128 MB page cache, MongoDB with 256 MB cache.
- Ten start nodes, one round to warm up, then five timed rounds. The table shows the median of 50 calls, measured in Python, so it includes the
  connection.
- Every count is compared with a breadth-first search in plain Python.
- MongoDB uses `$graphLookup` over an array of neighbours, Neo4j a path of variable length. Both find the start through an index.

The first version of this measurement was unfair to Neo4j. It kept the query plans made for the small graph and scanned all 100,000 nodes to find the
start, which cost about 7 ms. The script now asks for new plans after loading and checks that the index is used.

```bash
docker compose up -d --wait
python bench/run.py
```
