#!/usr/bin/env python3
"""Minimum Spanning Tree Blitz solver.

Reads one weighted undirected graph and prints the exact total weight of
its minimum spanning tree, or -1 when the graph is not connected.

Input:  first line "V E", then E lines "u v w" with 0-based endpoints
        and an integer weight (weights may be negative, edges may repeat,
        self-loops are ignored by the algorithm).
Output: one integer on its own line.

Modes (the grader runs one case per execution):
  * File mode: when MAKEFUN_INPUT_DIR (default /input) holds *.in files,
    each file is solved and the answer written to
    MAKEFUN_OUTPUT_DIR/<same name>.out (default /output).
  * Pipe mode: otherwise the graph is read from stdin and the answer is
    written to stdout.

Method: Kruskal with three constant-factor choices, each picked by local
benchmarks against tuple-edge Kruskal and heap/dense Prim:
  * Parsing is the bottleneck on large inputs, so big inputs go through
    the C JSON scanner (whitespace translated to commas) with a plain
    map(int, split) fallback for anything JSON rejects (leading zeros,
    '+' signs, irregular spacing). Both paths yield identical ints.
  * Edges live in three flat lists (u, v, w) and are ordered by sorting
    an index list with the weight list's __getitem__ as key. That avoids
    building E tuples and, on many-equal-weights inputs, avoids tuple
    tie-break comparisons entirely.
  * When E is far larger than V, a median-of-sample partition filter
    (quickselect-style) processes only the light half first and recurses;
    Kruskal stops as soon as V-1 edges are accepted, so the heavy tail
    is often never sorted. Equal-weight inputs defeat the partition
    (one side keeps ~everything) and fall back to the plain index sort,
    which is fastest exactly there.
Union-find is inlined with path halving and union by size. Pure
standard library, deterministic, no network.
"""

import os
import sys

_INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
_OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

# bytes.translate table: ASCII whitespace -> ',' for the JSON fast parse.
_COMMA = bytes(44 if i in (9, 10, 13, 32) else i for i in range(256))


def _parse(data):
    """All ints in *data* as a list, fastest stdlib path first."""
    if len(data) > 32768:
        try:
            import json

            if b"\r" in data:
                data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
            return json.loads(b"[" + data.strip().translate(_COMMA) + b"]")
        except Exception:
            pass  # irregular spacing / leading zeros / '+': use map below
    return list(map(int, data.split()))


def solve(data):
    """MST total weight of the graph in *data* (bytes), or -1."""
    # Header first: trivial cases never pay for parsing the edge list.
    head = data.split(None, 2)
    if len(head) < 2:
        return -1
    v_count = int(head[0])
    e_count = int(head[1])
    if v_count <= 1:
        return 0 if v_count == 1 else -1
    if e_count < v_count - 1:
        return -1

    nums = _parse(data)
    end = 2 + 3 * e_count
    us = nums[2:end:3]
    vs = nums[3:end:3]
    ws = nums[4:end:3]
    del nums

    parent = list(range(v_count))
    size = [1] * v_count
    total = 0
    need = v_count - 1
    wget = ws.__getitem__

    # Stack of index chunks, lightest first. A chunk far bigger than the
    # number of edges still needed is split at a sampled median weight;
    # only the light side is touched until it is exhausted.
    # The filter only pays when the graph is dense (benchmarked: it helps
    # at E/V ~ 250, hurts at E/V ~ 4, where sorting everything is cheap
    # relative to the V-1 edges Kruskal must scan anyway).
    dense = len(ws) > v_count * 16
    stack = [list(range(len(ws)))]
    while stack and need:
        idx = stack.pop()
        if dense and len(idx) > need * 3 and len(idx) > 8192:
            step = len(idx) // 64
            sample = sorted(ws[idx[i]] for i in range(0, len(idx), step))
            pivot = sample[len(sample) // 2]
            low = [i for i in idx if ws[i] <= pivot]
            if len(low) * 10 < len(idx) * 9:
                stack.append([i for i in idx if ws[i] > pivot])
                stack.append(low)
                continue
        idx.sort(key=wget)
        for i in idx:
            u = us[i]
            v = vs[i]
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += ws[i]
                need -= 1
                if not need:
                    break
    return total if not need else -1


def main():
    try:
        names = sorted(n for n in os.listdir(_INPUT_DIR) if n.endswith(".in"))
    except OSError:
        names = []
    if names:
        os.makedirs(_OUTPUT_DIR, exist_ok=True)
        for name in names:
            with open(os.path.join(_INPUT_DIR, name), "rb") as fh:
                answer = solve(fh.read())
            out_path = os.path.join(_OUTPUT_DIR, name[:-3] + ".out")
            with open(out_path, "w") as fh:
                fh.write("%d\n" % answer)
            os.chmod(out_path, 0o644)
    else:
        sys.stdout.write("%d\n" % solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
