# Minimum Spanning Tree Blitz solver

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/joylouise/mst-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/joylouise/mst-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the [make.fun](https://make.fun) bounty
[Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa):
an exact minimum-spanning-tree solver in pure Python 3.13 (standard
library only), timed against a do-nothing control — pass every hidden
test, then least CPU time wins.

## Input / output

One graph: first line `V E`, then `E` lines `u v w` with 0-based
endpoints and an integer weight. The program prints one integer: the
exact total weight of the minimum spanning tree, or `-1` when the graph
is not connected.

```sh
$ printf '4 5\n0 1 1\n1 2 2\n2 3 3\n0 3 10\n0 2 4\n' | python3 main.py
6
```

File mode (how the grader runs it): when `MAKEFUN_INPUT_DIR` (default
`/input`) holds `*.in` files, each is solved and its answer written to
`MAKEFUN_OUTPUT_DIR/<name>.out` (default `/output`). With no input
files, the graph is read from stdin and the answer written to stdout.
Per the kit rules each test holds at most 50,000 vertices and 100,000
edges, weights run 0 to 2^62-1, and the answer (which can pass 2^63)
is written in full.

## How it is fast

Kruskal's algorithm, with the constant factors chosen by benchmarking
against tuple-edge Kruskal and heap/dense Prim on large sparse, dense,
many-equal-weights and disconnected graphs:

- **Parsing** dominates large cases, so big inputs go through the C
  JSON scanner (whitespace translated to commas in one C pass), with a
  `map(int, split)` fallback for anything JSON rejects.
- **Edge order** comes from sorting an index list keyed by the weight
  list's `__getitem__` — no per-edge tuples, and no tuple tie-break
  comparisons on equal-weight inputs.
- **Partition filter**: when `E` is far larger than `V`, edges are
  split at a sampled median weight and only the light side is processed
  first; Kruskal stops at `V-1` accepted edges, so the heavy tail is
  often never sorted. Equal-weight inputs fall back to the plain sort.
- Union-find is inlined with path halving and union by size; trivial
  cases (`V <= 1`, `E < V-1`) answer from the header alone.

## Files

- `main.py` — the solver (the grader entrypoint).
- `sample.txt` / `check_sample.py` — a tiny public check:
  `python3 main.py < sample.txt | python3 check_sample.py`.

MIT licensed; see `LICENSE`.
