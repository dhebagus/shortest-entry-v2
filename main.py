"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out.
Dijkstra once per distinct query source, exact Python integers.
Standard library only, no network, no stdin/stdout use.
"""

import os
from heapq import heappush, heappop

INPUT_DIR = '/input'
OUTPUT_DIR = '/output'


def _run_source(s, targets, adj, dist, seen, settled, stamp, answers):
    """Dijkstra from s; fills answers for every target in `targets`.

    targets: dict target -> list of answer indices. Entries are popped as
    their target settles, so whatever is left afterwards is unreachable.
    Early exit as soon as every target of this source has settled.
    Distance arrays are version-stamped, so a new source costs O(1).
    """
    # Source with no outgoing edge reaches nothing (s == t handled already).
    if not adj[s]:
        return
    push = heappush
    pop = heappop
    dist[s] = 0
    seen[s] = stamp
    heap = [(0, s)]
    remaining = len(targets)
    while heap:
        d, u = pop(heap)
        if d != dist[u] or settled[u] == stamp:
            continue
        settled[u] = stamp
        idxs = targets.pop(u, None)
        if idxs is not None:
            ds = str(d)
            for i in idxs:
                answers[i] = ds
            remaining -= 1
            if remaining == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if seen[v] != stamp or nd < dist[v]:
                seen[v] = stamp
                dist[v] = nd
                push(heap, (nd, v))


def main():
    names = os.listdir(INPUT_DIR)
    in_name = names[0]
    in_path = os.path.join(INPUT_DIR, in_name)
    with open(in_path, 'rb') as f:
        data = f.read()

    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    answers = ['-1'] * q

    # Fast path: no edges at all. Answer is 0 iff s == t, else -1.
    if m == 0:
        p = 3
        for i in range(q):
            s = nums[p]
            t = nums[p + 1]
            p += 2
            if s == t:
                answers[i] = '0'
        _write_output(in_name, answers)
        return

    # Build adjacency: list of lists of (v, w). Directed, keep every
    # parallel edge and every zero-weight edge.
    adj = [[] for _ in range(n)]
    p = 3
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        adj[u].append((v, w))

    # Group queries by source; within a source, by target (duplicates share).
    by_src = {}
    for i in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        if s == t:
            answers[i] = '0'
            continue
        tgt = by_src.get(s)
        if tgt is None:
            by_src[s] = {t: [i]}
        else:
            lst = tgt.get(t)
            if lst is None:
                tgt[t] = [i]
            else:
                lst.append(i)

    dist = [0] * n
    seen = [0] * n
    settled = [0] * n
    stamp = 0
    for s, targets in by_src.items():
        stamp += 1
        _run_source(s, targets, adj, dist, seen, settled, stamp, answers)

    _write_output(in_name, answers)


def _write_output(in_name, answers):
    base = os.path.splitext(in_name)[0]
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, base + '.out')
    with open(out_path, 'w') as f:
        f.write('\n'.join(answers))
        f.write('\n')


if __name__ == '__main__':
    main()
