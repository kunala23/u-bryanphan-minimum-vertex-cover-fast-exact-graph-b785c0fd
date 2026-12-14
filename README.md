# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/kunala23/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/kunala23/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover sizes for batches of up to 64 undirected graphs
of up to 40 vertices, in pure Python (standard library only).

`main.py` reads the batch from the single file in `/input` (or
`$MAKEFUN_INPUT_DIR`) and writes one integer per graph, in input order, to
the matching `.out` file in `/output` (or `$MAKEFUN_OUTPUT_DIR`).
Duplicate and reversed edge lines are treated as one edge.

## Method

A minimum vertex cover is the complement of a maximum independent set, so
the program computes the independence number of each graph and subtracts
it from the number of non-isolated vertices:

- adjacency is stored as integer bitmasks, one per vertex;
- each connected component is solved separately;
- a vertex of degree at most one is always taken into some maximum
  independent set, removing it and its neighbour (leaf reduction);
- a clique contributes one, and a disjoint union of cycles contributes
  half of each cycle, rounded down;
- otherwise the search branches on a vertex of maximum degree: take it
  (removing its closed neighbourhood) or leave it out;
- results are memoised by vertex mask, so repeated subgraphs are solved
  once.

## Run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```
