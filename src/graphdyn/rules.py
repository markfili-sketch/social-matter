"""Rules: how one node changes, given how many contacts are in each state.

A rule is a frozen dataclass, so its fields are also its settings in a scenario file.
State 0 is always the resting state. To add a rule, subclass `Rule`, register it, and
write `update` with this convention, which the engine relies on:

    `draws` holds one number in [0, 1) per node. A random change with probability p
    happens when draw < p. So `draws` full of zeros makes every possible change happen,
    and a state that survives it can never change.

See docs/engine.md for the formulas.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, fields
from typing import ClassVar

import numpy as np

from .registry import RULES

PerNodeInt = int | np.ndarray  # one value for all nodes, or one value for each
PerNodeFloat = float | np.ndarray
EPS = 1e-9  # so that 0.1 * 10 contacts reach a threshold of 1


class Rule(ABC):
    states: ClassVar[tuple[str, ...]]
    permanent: ClassVar[bool] = False  # True when nodes can never return to rest

    @property
    def random(self) -> bool:
        return False

    @property
    def lasting(self) -> bool:
        """True when a node never leaves a state other than rest."""
        return self.permanent

    @abstractmethod
    def update(self, state: np.ndarray, counts: np.ndarray, draws: np.ndarray) -> np.ndarray:
        """Next state of all nodes. Must not change its arguments."""

    def check(self, n: int) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            if isinstance(value, np.ndarray) and value.shape != (n,):
                raise ValueError(f"{field.name} must have one value per node")


def _whole(name, value, low):
    array = np.asarray(value)
    if array.dtype.kind not in "iu" or (array < low).any():
        raise ValueError(f"{name} must be a whole number, {low} or more")


def _probability(name, value):
    array = np.asarray(value)
    if array.dtype.kind not in "iuf" or not ((array >= 0) & (array <= 1)).all():
        raise ValueError(f"{name} must be between 0 and 1")


@RULES.add("threshold")
@dataclass(frozen=True, eq=False)
class Threshold(Rule):
    """Active after `threshold` active contacts, forever. The rule of studies 1 and 2."""

    threshold: PerNodeInt
    states = ("inactive", "active")
    permanent = True

    def __post_init__(self):
        _whole("threshold", self.threshold, 1)

    def update(self, state, counts, draws):
        return np.where(counts[1] >= self.threshold, 1, state)


@RULES.add("reversible")
@dataclass(frozen=True, eq=False)
class Reversible(Rule):
    """Active after `on` active contacts, and only while at least `off` remain active.

    off = 0 never lets go. off < on gives a node memory: between the two values it
    stays as it is.
    """

    on: PerNodeInt
    off: PerNodeInt
    states = ("inactive", "active")

    def __post_init__(self):
        _whole("on", self.on, 1)
        _whole("off", self.off, 0)
        if (np.asarray(self.off) > np.asarray(self.on)).any():
            raise ValueError("off must not be larger than on")

    @property
    def lasting(self):
        return not np.any(self.off)

    def update(self, state, counts, draws):
        return np.where(state == 1, counts[1] >= self.off, counts[1] >= self.on).astype(state.dtype)


@RULES.add("chance")
@dataclass(frozen=True, eq=False)
class Chance(Rule):
    """Each active contact activates a node with probability `spread` at every step.

    An active node stops with probability `stop`. Then it is `spent` for good, or
    returns to rest when `again` is true.
    """

    spread: PerNodeFloat
    stop: PerNodeFloat = 0.0
    again: bool = False
    states = ("inactive", "active", "spent")

    def __post_init__(self):
        _probability("spread", self.spread)
        _probability("stop", self.stop)

    @property
    def random(self):
        return True

    def update(self, state, counts, draws):
        caught = draws < 1 - (1 - np.asarray(self.spread, dtype=float)) ** counts[1]
        ended = draws < self.stop
        new = np.where((state == 0) & caught, 1, state)
        return np.where((state == 1) & ended, 0 if self.again else 2, new)


@RULES.add("competing")
@dataclass(frozen=True, eq=False)
class Competing(Rule):
    """Two items, a and b. A node holds one of them at most.

    `echo`: how much a contact holding b also counts as hearing a. 0 means b never
    mentions a; 1 means every b repeats a in full.
    `tie`: what a resting node does when both thresholds are met in the same step.
    `more` takes the item with more support, and waits when support is equal.
    `switch`: contacts with the other item needed to change side, if they also outnumber
    those with the present item. 0 means nobody changes side.
    """

    threshold_a: PerNodeInt
    threshold_b: PerNodeInt
    echo: float = 0.0
    tie: str = "more"
    switch: PerNodeInt = 0
    states = ("inactive", "a", "b")

    def __post_init__(self):
        _whole("threshold_a", self.threshold_a, 1)
        _whole("threshold_b", self.threshold_b, 1)
        _whole("switch", self.switch, 0)
        _probability("echo", self.echo)
        if self.tie not in ("a", "b", "more"):
            raise ValueError("tie must be a, b or more")

    @property
    def lasting(self):
        return not np.any(self.switch)

    def update(self, state, counts, draws):
        heard_a, heard_b = counts[1] + self.echo * counts[2], counts[2]
        a, b = heard_a + EPS >= self.threshold_a, heard_b >= self.threshold_b
        if self.tie == "more":
            both = np.where(heard_a > heard_b + EPS, 1, np.where(heard_b > heard_a + EPS, 2, 0))
        else:
            both = 1 if self.tie == "a" else 2
        choice = np.where(a & b, both, np.where(a, 1, np.where(b, 2, 0)))
        new = np.where(state == 0, choice, state)
        may = np.asarray(self.switch) > 0
        to_b = (state == 1) & may & (heard_b >= self.switch) & (heard_b > heard_a + EPS)
        to_a = (state == 2) & may & (heard_a + EPS >= self.switch) & (heard_a > heard_b + EPS)
        return np.where(to_b, 2, np.where(to_a, 1, new))
