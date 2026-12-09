#!/usr/bin/env python3
"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in and writes the answers to
/output/<id>.out. For every query (s, t) the answer is the least total
weight of a directed path from s to t, or -1 when t is unreachable.

Algorithm: Dijkstra's algorithm with a binary heap (heapq), run once per
distinct query source, stopping as soon as every target asked from that
source is settled. The graph is stored in flat CSR arrays so the inner
relaxation loop touches plain lists only, and distances use a generation
stamp so a new source never pays an O(N) reset. All arithmetic is exact
Python integers (path totals pass 2**53 on the hidden tests).

Uses the standard library only and runs deterministically: the same
input always produces byte-identical output.
"""

import os
import sys
from heapq import heappop, heappush

INF = 1 << 62  # larger than any reachable path total (<= ~1.1e16)


def solve(in_path, out_path):
    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))

    n = nums[0]
    m = nums[1]
    q = nums[2]

    # Queries follow the edges: M triples, then Q pairs.
    base = 3 + 3 * m

    ans = ["-1"] * q

    # Group query indices by source, then by target (duplicates share work).
    by_src = {}
    for qi in range(q):
        s = nums[base + 2 * qi]
        t = nums[base + 2 * qi + 1]
        if s == t:
            ans[qi] = "0"
            continue
        tgt = by_src.get(s)
        if tgt is None:
            by_src[s] = {t: [qi]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [qi]
            else:
                lst.append(qi)

    if m == 0 or not by_src:
        # No edges: every non-trivial query is unreachable (already -1).
        with open(out_path, "w") as f:
            f.write("\n".join(ans))
            f.write("\n")
        return

    # Build the graph as flat CSR arrays: head[u]..head[u+1] indexes the
    # outgoing edges of u in `to` / `w`.
    deg = [0] * n
    idx = 3
    for _ in range(m):
        deg[nums[idx]] += 1
        idx += 3

    head = [0] * (n + 1)
    for u in range(n):
        head[u + 1] = head[u] + deg[u]

    to = [0] * m
    w = [0] * m
    pos = head[:]  # fill cursors
    idx = 3
    for _ in range(m):
        u = nums[idx]
        p = pos[u]
        pos[u] = p + 1
        to[p] = nums[idx + 1]
        w[p] = nums[idx + 2]
        idx += 3

    dist = [0] * n
    seen = [0] * n  # generation stamp: seen[v] == mark means dist[v] is live
    mark = 0

    for s, targets in by_src.items():
        mark += 1
        heap = [(0, s)]
        dist[s] = 0
        seen[s] = mark
        remaining = len(targets)

        while heap and remaining:
            d, u = heappop(heap)
            if d != dist[u]:
                continue  # stale heap entry
            lst = targets.get(u)
            if lst is not None:
                text = str(d)
                for qi in lst:
                    ans[qi] = text
                remaining -= 1
                if remaining == 0:
                    break
            start = head[u]
            end = head[u + 1]
            for ei in range(start, end):
                v = to[ei]
                nd = d + w[ei]
                if seen[v] != mark or nd < dist[v]:
                    dist[v] = nd
                    seen[v] = mark
                    heappush(heap, (nd, v))

    with open(out_path, "w") as f:
        f.write("\n".join(ans))
        f.write("\n")


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        # Grading layout: the single case file in /input, answers to /output.
        names = [name for name in os.listdir("/input") if name.endswith(".in")]
        in_name = names[0]
        in_path = os.path.join("/input", in_name)
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", in_name[:-3] + ".out")
    solve(in_path, out_path)


if __name__ == "__main__":
    main(sys.argv)
