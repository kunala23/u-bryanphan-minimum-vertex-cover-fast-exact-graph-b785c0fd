#!/usr/bin/env python3
"""Exact minimum vertex cover sizes for a batch of small graphs.

Reads the single batch file in the input directory and writes one answer
per graph to the output directory. For each graph the answer is

    vertices - (size of a maximum independent set),

and the independent set is found as a maximum clique of the complement
graph with a Tomita-style branch and bound: candidates are greedily
coloured, the colour numbers bound what any branch can still reach, and
branches that cannot beat the incumbent are cut. Connected components are
solved apart, isolated vertices never enter the search, and duplicate or
reversed edge lines collapse into one adjacency bit.
"""

import os
import stat
from pathlib import Path


def colour_sort(adj, verts):
    """Greedy colouring of the complement graph over `verts`.

    Returns (order, colours): vertices sorted so colour numbers are
    non-decreasing, each colour bounding the clique reachable through the
    vertices up to that point.
    """
    order = []
    colours = []
    uncoloured = list(verts)
    colour = 0
    while uncoloured:
        colour += 1
        class_mask = 0
        rest = []
        for v in uncoloured:
            if not (adj[v] & class_mask):
                order.append(v)
                colours.append(colour)
                class_mask |= 1 << v
            else:
                rest.append(v)
        uncoloured = rest
    return order, colours


def max_clique(adj, verts):
    """Size of a maximum clique in the graph given by bitmask adjacency."""
    best = 0
    order, colours = colour_sort(adj, verts)
    stack = [(order, colours, 0)]
    while stack:
        cand, bounds, depth = stack.pop()
        while cand:
            if depth + bounds[-1] <= best:
                break
            v = cand.pop()
            bounds.pop()
            neighbours = adj[v]
            new_cand = [u for u in cand if (neighbours >> u) & 1]
            if new_cand:
                new_order, new_bounds = colour_sort(adj, new_cand)
                if depth + 1 + new_bounds[-1] > best:
                    stack.append((cand, bounds, depth))
                    cand, bounds, depth = new_order, new_bounds, depth + 1
                    continue
            elif depth + 1 > best:
                best = depth + 1
    return best


def cover_size(n, edges):
    """Minimum vertex cover size of one graph."""
    adj = [0] * n
    for u, v in edges:
        if u != v:
            adj[u] |= 1 << v
            adj[v] |= 1 << u
    seen = [False] * n
    total = 0
    for start in range(n):
        if seen[start] or adj[start] == 0:
            seen[start] = True
            continue
        # One connected component, gathered by flood fill.
        component = []
        stack = [start]
        seen[start] = True
        while stack:
            v = stack.pop()
            component.append(v)
            neighbours = adj[v]
            while neighbours:
                low = neighbours & -neighbours
                u = low.bit_length() - 1
                neighbours ^= low
                if not seen[u]:
                    seen[u] = True
                    stack.append(u)
        # Complement adjacency inside the component: an independent set of
        # the graph is a clique of the complement.
        comp_mask = 0
        for v in component:
            comp_mask |= 1 << v
        complement = [0] * n
        for v in component:
            complement[v] = comp_mask & ~adj[v] & ~(1 << v)
        total += len(component) - max_clique(complement, component)
    return total


def solve_batch(data):
    numbers = iter(data.split())
    t = int(next(numbers))
    answers = []
    for _ in range(t):
        n = int(next(numbers))
        m = int(next(numbers))
        edges = [(int(next(numbers)), int(next(numbers))) for _ in range(m)]
        answers.append(str(cover_size(n, edges)))
    return "\n".join(answers) + "\n"


def main():
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    batch = next(p for p in sorted(input_dir.iterdir()) if p.is_file())
    result = solve_batch(batch.read_bytes())
    output_dir.mkdir(parents=True, exist_ok=True)
    for child in output_dir.iterdir():
        if child.is_file() or child.is_symlink():
            child.unlink()
    out = output_dir / (batch.stem + ".out")
    out.write_text(result, encoding="utf-8")
    out.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)


if __name__ == "__main__":
    main()
