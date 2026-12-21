"""Networks as arrays of arcs. An undirected edge is stored as two arcs."""

import csv
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .registry import NETWORKS


@dataclass(frozen=True, eq=False)
class Network:
    """`source[i]` acts on `target[i]`. Nodes are 0..n-1; `labels` keeps outside names."""

    n: int
    source: np.ndarray
    target: np.ndarray
    groups: np.ndarray
    labels: tuple = ()

    @classmethod
    def from_edges(cls, n: int, edges: Iterable, *, directed=False, groups=None, labels=()):
        pairs = np.array(list(edges), dtype=np.int64).reshape(-1, 2)
        if n < 1:
            raise ValueError("a network needs at least one node")
        if len(pairs) and (pairs.min() < 0 or pairs.max() >= n):
            raise ValueError("an edge names a node outside the network")
        if (pairs[:, 0] == pairs[:, 1]).any():
            raise ValueError("an edge joins a node to itself")
        arcs = pairs if directed else np.vstack([pairs, pairs[:, ::-1]])
        if len(np.unique(arcs, axis=0)) != len(arcs):
            raise ValueError("an edge appears twice")
        groups = np.zeros(n, dtype=np.int64) if groups is None else np.asarray(groups)
        if groups.shape != (n,):
            raise ValueError("groups must label every node once")
        labels = tuple(labels)
        if labels and (len(labels) != n or len(set(labels)) != n):
            raise ValueError("labels must name every node once")
        return cls(n, arcs[:, 0], arcs[:, 1], groups, labels)

    @classmethod
    def from_networkx(cls, graph, groups=None):
        if graph.is_multigraph():
            raise ValueError("parallel edges are not supported")
        names = list(graph)
        index = {name: i for i, name in enumerate(names)}
        return cls.from_edges(
            len(names), ((index[a], index[b]) for a, b in graph.edges), directed=graph.is_directed(),
            groups=None if groups is None else [groups[name] for name in names], labels=names)

    def counts(self, state: np.ndarray, n_states: int) -> np.ndarray:
        """counts[s, i]: how many nodes acting on i are in state s."""
        cells = state[self.source].astype(np.int64) * self.n + self.target
        return np.bincount(cells, minlength=n_states * self.n).reshape(n_states, self.n)

    @property
    def reach(self) -> np.ndarray:
        """How many nodes each node acts on."""
        return np.bincount(self.source, minlength=self.n)


# Networks for scenario files. Each is a dataclass with `build(rng, folder)`.


@NETWORKS.add("random-regular")
@dataclass(frozen=True)
class RandomRegular:
    nodes: int
    degree: int

    def build(self, rng, folder: Path) -> Network:
        import networkx as nx

        return Network.from_networkx(
            nx.random_regular_graph(self.degree, self.nodes, seed=int(rng.integers(2**32))))


@NETWORKS.add("edge-list")
@dataclass(frozen=True)
class EdgeList:
    """CSV with columns source,target. `groups`: optional CSV with columns node,group."""

    path: str
    directed: bool = False
    groups: str = ""

    def inputs(self) -> tuple:
        """Files read by `build`, for the manifest."""
        return tuple(x for x in (self.path, self.groups) if x)

    def build(self, rng, folder: Path) -> Network:
        edges = _read(folder / self.path, ("source", "target"))
        rows = _read(folder / self.groups, ("node", "group")) if self.groups else []
        group_of = dict(rows)
        if len(group_of) != len(rows):
            raise ValueError("a node appears twice in the group file")
        names = sorted({x for edge in edges for x in edge} | set(group_of))
        if self.groups and (missing := set(names) - set(group_of)):
            raise ValueError(f"nodes without a group: {', '.join(sorted(missing)[:5])}")
        index = {name: i for i, name in enumerate(names)}
        codes = {g: i for i, g in enumerate(sorted(set(group_of.values())))}
        return Network.from_edges(
            len(names), [(index[a], index[b]) for a, b in edges], directed=self.directed,
            groups=[codes[group_of[x]] for x in names] if self.groups else None, labels=names)


def _read(path: Path, columns) -> list[tuple]:
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if missing := set(columns) - set(reader.fieldnames or ()):
            raise ValueError(f"{path.name}: missing column {', '.join(sorted(missing))}")
        rows = [tuple(row[c] for c in columns) for row in reader]
    if any(not value for row in rows for value in row):
        raise ValueError(f"{path.name}: empty value")
    return rows
