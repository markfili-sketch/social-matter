"""Social networks for the general engine: the grouped networks of version 2."""

from dataclasses import dataclass
from pathlib import Path

from graphdyn.network import Network
from graphdyn.registry import NETWORKS

from .design import make_arms


@NETWORKS.add("grouped")
@dataclass(frozen=True)
class Grouped:
    """Equal groups, equal degrees, and a chosen share of ties between groups.

    For one seed, networks with different shares come from the same ring lattices and
    the same sequence of swaps.
    """

    cross_share: float
    groups: int = 4
    size: int = 50
    degree: int = 8
    tolerance: float = 0.02

    def __post_init__(self):
        if not 0 < self.cross_share < 1 or self.groups < 2:
            raise ValueError("cross_share must be between 0 and 1, with 2 groups or more")
        if self.degree % 2 or not 0 < self.degree < self.size:
            raise ValueError("degree must be even, positive and smaller than size")

    def build(self, rng, folder: Path) -> Network:
        arm = f"lattice-{self.cross_share}"
        graphs, groups, _ = make_arms(int(rng.integers(2**32)), [arm], self.groups, self.size,
                                      self.degree, self.tolerance)
        return Network.from_networkx(graphs[arm], groups)
