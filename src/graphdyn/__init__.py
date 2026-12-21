"""Synchronous dynamics on graphs, with interchangeable rules.

The package knows nothing about messages, people or machines. A field of use adds its
own networks and labels on top (see `social_matter.networks`).
"""

from .engine import Seeding, Trajectory, loop, simulate
from .network import Network
from .rules import Chance, Competing, Reversible, Rule, Threshold

__all__ = ["Chance", "Competing", "Network", "Reversible", "Rule", "Seeding", "Threshold",
           "Trajectory", "loop", "simulate"]
