"""Repeat a run saved by the browser simulator, and compare every step.

The file holds everything the run used: edges, groups, rule, starts and random numbers.
"""

import numpy as np

from .engine import Seeding, simulate
from .network import Network
from .registry import RULES

FORMAT = "social-matter-run-1"


class _Tape:
    """Gives saved random numbers in place of a generator."""

    def __init__(self, rows):
        self.rows = iter(rows)

    def random(self, n):
        row = np.asarray(next(self.rows, ()), dtype=float)
        if row.shape != (n,):
            raise ValueError("the file has too few random numbers")
        return row


def replay(saved: dict) -> list[tuple[str, int]]:
    """Check each run in the file. Returns (name, steps), or raises ValueError."""
    if not isinstance(saved, dict) or saved.get("format") != FORMAT:
        raise ValueError(f"not a saved run of the simulator ({FORMAT})")
    done = []
    for i, run in enumerate(saved["runs"]):
        try:
            settings = {k: np.array(v) if isinstance(v, list) else v
                        for k, v in run["rule"].items() if k != "kind"}
            rule = RULES.find(run["rule"]["kind"])(**settings)
            network = Network.from_edges(len(run["groups"]), run["edges"], groups=run["groups"])
            result = simulate(network, rule, [Seeding(**s) for s in run["seedings"]],
                              max_steps=run["max_steps"], rng=_Tape(run["draws"]))
        except (KeyError, TypeError) as error:
            raise ValueError(f"run {i}: damaged file ({error})") from None
        if (result.states.tolist(), result.stop, result.period) != (
                run["states"], run["stop"], run["period"]):
            raise ValueError(f"run {i}: the steps differ from the saved ones")
        done.append((run["name"], result.steps))
    return done
