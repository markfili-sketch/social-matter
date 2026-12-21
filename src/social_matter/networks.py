"""Social networks for the general engine: the grouped networks of version 2."""

from dataclasses import dataclass
from pathlib import Path

import networkx as nx

from graphdyn.network import Network
from graphdyn.registry import NETWORKS

from .design import make_arms
from .graphs import GenerationError
from .shuffle import shuffle_inner


@NETWORKS.add("grouped")
@dataclass(frozen=True)
class Grouped:
    """Equal groups, equal degrees, and a chosen share of ties between groups.

    For one seed, networks with different shares come from the same ring lattices and
    the same sequence of swaps. `inner_tries` then rewires ties inside groups only, with
    that many tries for each tie of the network.
    """

    cross_share: float
    groups: int = 4
    size: int = 50
    degree: int = 8
    tolerance: float = 0.02
    inner_tries: float = 0.0

    def __post_init__(self):
        if not 0 < self.cross_share < 1 or self.groups < 2:
            raise ValueError("cross_share must be between 0 and 1, with 2 groups or more")
        if self.degree % 2 or not 0 < self.degree < self.size:
            raise ValueError("degree must be even, positive and smaller than size")
        if self.inner_tries < 0:
            raise ValueError("inner_tries must be 0 or more")

    def build(self, rng, folder: Path) -> Network:
        arm = f"lattice-{self.cross_share}"
        graphs, groups, _ = make_arms(int(rng.integers(2**32)), [arm], self.groups, self.size,
                                      self.degree, self.tolerance)
        graph = graphs[arm]
        if not self.inner_tries:
            return Network.from_networkx(graph, groups)
        names = list(groups)
        edges = [tuple(sorted(e)) for e in graph.edges]
        for _ in range(20):
            made = shuffle_inner(edges, groups, rng, tries=round(self.inner_tries * len(edges)))
            graph = nx.Graph(made.edges)
            if nx.is_connected(graph):
                return Network.from_edges(len(names), made.edges, groups=[groups[i] for i in names])
        raise GenerationError("rewiring inside groups kept breaking the network apart")
