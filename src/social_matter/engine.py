"""Synchronous threshold rule (PROJECT_PLAN.md, section 4.2).

    A(t+1) = A(t) | { i : |N(i) & A(t)| >= k }

Every update reads only A(t). Sharing is permanent, each neighbor counts once,
and the process stops when an update adds nobody.
"""

from collections.abc import Hashable, Iterable, Mapping
from dataclasses import dataclass

import networkx as nx


@dataclass(frozen=True)
class Step:
    """State at time `index`. Step 0 holds the initial sharers."""

    index: int
    shared: frozenset
    exposed: frozenset  # nodes, sharers included, with a neighbor in `shared`
    new: frozenset


@dataclass(frozen=True)
class Run:
    n: int
    k: int | Mapping[Hashable, int]
    steps: tuple[Step, ...]

    @property
    def final(self) -> Step:
        return self.steps[-1]

    @property
    def final_share(self) -> float:
        return len(self.final.shared) / self.n


def _check(graph: nx.Graph, initial: frozenset, k) -> None:
    if graph.is_directed() or graph.is_multigraph():
        raise ValueError("graph must be simple and undirected")
    if graph.number_of_nodes() == 0:
        raise ValueError("graph must have at least one node")
    if nx.number_of_selfloops(graph):
        raise ValueError("graph must not contain self-loops")
    if not nx.is_connected(graph):
        raise ValueError("graph must be connected")
    if isinstance(k, Mapping) and set(k) != set(graph):
        raise ValueError("k must give one threshold for every node")
    for value in set(k.values()) if isinstance(k, Mapping) else {k}:
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError("k must be a positive integer")
    if unknown := initial - set(graph):
        raise ValueError(f"initial nodes not in graph: {sorted(map(repr, unknown))}")


def simulate(graph: nx.Graph, initial: Iterable[Hashable], k) -> Run:
    """Run the process to its stopping state. `initial` may be empty.

    `k` is one threshold for all nodes, or a mapping from node to threshold.
    """
    start = frozenset(initial)
    _check(graph, start, k)
    threshold = k if isinstance(k, Mapping) else dict.fromkeys(graph, k)
    shared = new = start
    steps = []
    while True:
        counts = {i: sum(j in shared for j in graph[i]) for i in graph}
        exposed = frozenset(i for i, c in counts.items() if c)
        steps.append(Step(len(steps), shared, exposed, new))
        new = frozenset(i for i, c in counts.items() if c >= threshold[i]) - shared
        if not new:
            return Run(graph.number_of_nodes(), k, tuple(steps))
        shared = shared | new


def external_share(run: Run, groups: Mapping[Hashable, Hashable], origin: Hashable) -> float:
    """Fraction of all nodes outside `origin` that shared at the end (section 4.4)."""
    outside = {i for i, g in groups.items() if g != origin}
    if len(groups) != run.n or not run.final.shared <= set(groups):
        raise ValueError("groups must label every node exactly once")
    if not outside:
        raise ValueError("no nodes outside the origin group")
    return len(run.final.shared & outside) / len(outside)
