"""Paired graphs with equal degrees and different cross-group edge shares.

Two procedures (PROJECT_PLAN.md, sections 4.3 and 6):

- `lattice` (main): ring lattice in each group, then degree-preserving swaps that
  turn two within-group edges into two cross-group edges. The high-share graph
  continues from the low-share graph.
- `random` (EXP-05): one random regular graph on all nodes, then degree-preserving
  swaps that reduce the cross-group share. The low-share graph continues from the
  high-share graph. No lattice is ever built.
"""

from dataclasses import dataclass

import networkx as nx
import numpy as np

ATTEMPTS_PER_EDGE = 100
MAX_RESTARTS = 20


class GenerationError(RuntimeError):
    """The stopping rule of section 4.3 was reached without a valid pair."""


@dataclass(frozen=True)
class Pair:
    low: nx.Graph
    high: nx.Graph
    groups: dict[int, int]
    restarts: int


def ring_groups(n_groups: int, size: int, degree: int) -> list[tuple[int, int]]:
    if degree % 2 or not 0 < degree < size:
        raise ValueError("degree must be even, positive and smaller than the group size")
    return [
        tuple(sorted((g * size + i, g * size + (i + d) % size)))
        for g in range(n_groups)
        for i in range(size)
        for d in range(1, degree // 2 + 1)
    ]


def cross_share(edges, groups) -> float:
    edges = list(edges)
    return sum(groups[a] != groups[b] for a, b in edges) / len(edges)


def _swap(edges, groups, target, rng, direction):
    """Swap edge ends until the cross-group share passes `target`. Degrees never change.

    Returns the new edge list, or None when the attempt limit is reached.
    """
    edges = list(edges)
    present = set(edges)
    m = len(edges)
    cross = sum(groups[a] != groups[b] for a, b in edges)
    for _ in range(ATTEMPTS_PER_EDGE):
        picks = rng.integers(m, size=(m, 2)).tolist()
        flips = rng.integers(2, size=m).tolist()
        for (i, j), flip in zip(picks, flips):
            if direction * (cross / m - target) >= 0:
                return edges
            if i == j:
                continue
            (a, b), (c, d) = edges[i], edges[j]
            if flip:
                c, d = d, c
            if len({a, b, c, d}) < 4:
                continue
            old = (groups[a] != groups[b]) + (groups[c] != groups[d])
            gain = (groups[a] != groups[c]) + (groups[b] != groups[d]) - old
            if gain * direction <= 0:
                continue
            e, f = tuple(sorted((a, c))), tuple(sorted((b, d)))
            if e in present or f in present:
                continue
            present -= {edges[i], edges[j]}
            present |= {e, f}
            edges[i], edges[j] = e, f
            cross += gain
    return edges if direction * (cross / m - target) >= 0 else None


def _graph(edges, n) -> nx.Graph:
    graph = nx.empty_graph(n)
    graph.add_edges_from(edges)
    return graph


def make_pair(seed, low, high, n_groups=4, size=50, degree=8, tolerance=0.02, generator="lattice"):
    """Build one pair, or raise GenerationError after MAX_RESTARTS restarts."""
    if not 0 < low < high < 1:
        raise ValueError("shares must satisfy 0 < low < high < 1")
    if generator not in ("lattice", "random"):
        raise ValueError(f"unknown generator: {generator}")
    n = n_groups * size
    groups = {i: i // size for i in range(n)}
    for restart in range(MAX_RESTARTS + 1):
        rng = np.random.default_rng([seed, restart])
        if generator == "lattice":
            first = _swap(ring_groups(n_groups, size, degree), groups, low, rng, 1)
            second = first and _swap(first, groups, high, rng, 1)
            low_edges, high_edges = first, second
        else:
            start = nx.random_regular_graph(degree, n, seed=int(rng.integers(2**32)))
            start = sorted(tuple(sorted(e)) for e in start.edges)
            first = _swap(start, groups, high, rng, -1)
            second = first and _swap(first, groups, low, rng, -1)
            low_edges, high_edges = second, first
        if not (low_edges and high_edges):
            continue
        pair = Pair(_graph(low_edges, n), _graph(high_edges, n), groups, restart)
        if all(
            nx.is_connected(g) and abs(cross_share(g.edges, groups) - t) <= tolerance
            for g, t in ((pair.low, low), (pair.high, high))
        ):
            return pair
    raise GenerationError(f"no valid pair for seed {seed} after {MAX_RESTARTS} restarts")


def measures(graph: nx.Graph, groups) -> dict:
    degrees = [d for _, d in graph.degree]
    return {
        "cross_edge_share": cross_share(graph.edges, groups),
        "triangles": sum(nx.triangles(graph).values()) // 3,
        "mean_distance": nx.average_shortest_path_length(graph),
        "min_degree": min(degrees),
        "max_degree": max(degrees),
    }
