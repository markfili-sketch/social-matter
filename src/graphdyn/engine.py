"""The clock: applies a rule to all nodes at once until nothing can change."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import numpy as np

from .network import Network
from .rules import Rule


@dataclass(frozen=True, eq=False)
class Seeding:
    """Put `nodes` in `state` at time `step`, whatever they were doing.

    Pinned nodes never leave that state, unless a later seeding moves them.
    """

    nodes: Sequence[int]
    state: int = 1
    step: int = 0
    pinned: bool = False


@dataclass(frozen=True, eq=False)
class Trajectory:
    """`states[t, i]`: state of node i at time t.

    `stop` says why the run ended:
    stable: nothing can change any more; cycle: the last `period` states repeat for ever;
    limit: `max_steps` was reached first, so the end is not a final state.
    """

    states: np.ndarray
    stop: str
    period: int = 0

    @property
    def steps(self) -> int:
        return len(self.states) - 1

    def share(self, state: int = 1, nodes=None) -> float:
        """Share of nodes in `state` at the end, averaged over one period of a cycle."""
        end = self.states[-max(1, self.period):]
        return float(((end if nodes is None else end[:, nodes]) == state).mean())

    def at(self, step: int, state: int = 1, nodes=None) -> float:
        """Share of nodes in `state` at time `step`, also after the run ended."""
        index = step
        if step > self.steps:
            if self.stop == "limit":
                raise ValueError("the run stopped before this step")
            index = self.steps - self.period + (step - self.steps) % max(1, self.period)
        row = self.states[index]
        return float(((row if nodes is None else row[nodes]) == state).mean())

    def ever(self, state: int = 1, nodes=None) -> float:
        """Share of nodes that were in `state` at any time."""
        was = (self.states == state).any(axis=0)
        return float((was if nodes is None else was[nodes]).mean())

    def curve(self, state: int = 1) -> np.ndarray:
        return (self.states == state).mean(axis=1)


def whole_numbers(values, what: str) -> np.ndarray:
    """Node numbers as integers. Refuses 1.7, True and text instead of converting them."""
    array = np.asarray(values)
    if array.size == 0:
        return np.zeros(0, dtype=np.int64)
    if array.dtype.kind not in "iu":
        raise ValueError(f"{what} must be whole numbers")
    return array.astype(np.int64).reshape(-1)


def simulate(network: Network, rule: Rule, seedings: Iterable[Seeding], *,
             max_steps: int = 1000, rng: np.random.Generator | None = None,
             initial: np.ndarray | None = None) -> Trajectory:
    """Run `rule` on `network`. All nodes read the same state and change together."""
    rule.check(network.n)
    if rule.random and rng is None:
        raise ValueError("this rule is random: pass rng")
    if max_steps < 0:
        raise ValueError("max_steps must not be negative")
    schedule: dict[int, list] = {}
    for seeding in seedings:
        nodes = whole_numbers(seeding.nodes, "node numbers")
        whole_numbers([seeding.state], "states")
        whole_numbers([seeding.step], "steps")
        if len(nodes) and (nodes.min() < 0 or nodes.max() >= network.n):
            raise ValueError("a seeding names a node outside the network")
        if not 0 <= seeding.state < len(rule.states):
            raise ValueError(f"unknown state {seeding.state}")
        if not 0 <= seeding.step <= max_steps:
            raise ValueError("seeding step must be between 0 and max_steps")
        schedule.setdefault(seeding.step, []).append((nodes, seeding))
    last = max(schedule, default=0)

    if initial is None:
        state = np.zeros(network.n, dtype=np.int8)
    else:
        state = np.array(initial, dtype=np.int8)
        if state.shape != (network.n,) or not np.isin(state, range(len(rule.states))).all():
            raise ValueError("initial must give every node a known state")
    pinned = np.zeros(network.n, dtype=bool)
    zeros = np.zeros(network.n)

    def seed(state, step):
        for nodes, seeding in schedule.get(step, ()):
            state[nodes] = seeding.state
            pinned[nodes] = seeding.pinned
        return state

    def advance(state, draws):
        new = rule.update(state, network.counts(state, len(rule.states)), draws)
        return np.where(pinned, state, new).astype(np.int8)

    states = [seed(state, 0)]
    seen = {}
    for step in range(max_steps + 1):
        state = states[-1]
        settled = advance(state, zeros)
        if step >= last:
            if np.array_equal(settled, state):
                return Trajectory(np.array(states), "stable")
            if not rule.random:
                key = state.tobytes()
                if key in seen:
                    return Trajectory(np.array(states), "cycle", step - seen[key])
                seen[key] = step
        if step < max_steps:
            new = advance(state, rng.random(network.n)) if rule.random else settled
            states.append(seed(new, step + 1))
    return Trajectory(np.array(states), "limit")


def loop(network: Network, rule: Rule, order: Sequence[int], levels: Sequence[int], *,
         state: int = 1, max_steps: int = 1000, rng=None) -> list[dict]:
    """Hold more and more nodes in `state`, then let them go in the same way.

    At each level the first `level` nodes of `order` are pinned, and the run continues
    from where the previous level ended. If the way down differs from the way up at the
    same level, the outcome depends on history. After a level that reaches the step limit,
    every later level is marked `limit` too, because it starts from an unfinished state.
    Permanent rules are refused, because
    there the difference would only repeat the assumption.
    """
    if rule.lasting:
        raise ValueError("a loop needs a rule that lets nodes return to rest")
    levels = list(levels)
    if levels != sorted(set(levels)) or not levels or levels[0] < 0 or levels[-1] > len(order):
        raise ValueError("levels must increase and stay within the listed nodes")
    current, rows, cut = None, [], False
    path = [("up", v) for v in levels] + [("down", v) for v in levels[-2::-1]]
    for direction, level in path:
        run = simulate(network, rule, [Seeding(order[:level], state, pinned=True)],
                       max_steps=max_steps, rng=rng, initial=current)
        current = run.states[-1]
        cut = cut or run.stop == "limit"
        rows.append({"direction": direction, "level": level, "share": run.share(state),
                     "stop": "limit" if cut else run.stop})
    return rows
