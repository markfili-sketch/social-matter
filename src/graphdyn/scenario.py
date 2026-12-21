"""Scenario files: read, check, and turn into one plan per tested setting."""

import copy
import math
import tomllib
from dataclasses import MISSING, dataclass, field, fields
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np

from .registry import NETWORKS, RULES
from .rules import PerNodeFloat, PerNodeInt

PLACES = ("origin", "outside", "anywhere", "hubs")


class ScenarioError(ValueError):
    """A scenario file is wrong. The message names the setting."""


@dataclass(frozen=True)
class Start:
    """Who starts, with what, where and when.

    place: `origin` (one group, which changes at every run), `outside` (all other
    groups), `anywhere`, or `hubs` (nodes that act on most others).
    """

    count: int
    state: str = ""  # empty: the first state after rest
    place: str = "origin"
    step: int = 0
    pinned: bool = False


@dataclass(frozen=True)
class Report:
    """Which state to follow, and the external share that counts as a cascade.

    when: `end` counts nodes in that state when nothing changes any more. `ever` counts
    nodes that were in it at any time, for rules where nodes move on. `horizon` counts
    them at step `max_steps`, which then is part of the question.
    among: `outside` counts nodes outside the origin group. `others` counts all nodes that
    no [[start]] chose. It is the one to use when starters are not in a single group.
    """

    state: str = ""
    when: str = "end"
    among: str = "outside"
    cascade: float = 0.5


@dataclass(frozen=True)
class Vary:
    key: str
    values: list
    label: str = ""


@dataclass(frozen=True)
class Loop:
    """Hold more and more of the starters active, then let them go."""

    levels: list


@dataclass(frozen=True)
class Plan:
    """One complete setting, ready to run."""

    network: Any
    rule: type
    rule_settings: dict
    starts: tuple[Start, ...]


@dataclass(frozen=True)
class Scenario:
    name: str
    runs: int
    seed: int
    network: dict
    rule: dict
    start: list
    description: str = ""
    max_steps: int = 500
    labels: dict = field(default_factory=dict)
    report: Report = Report()
    vary: tuple[Vary, ...] = ()
    loop: Loop | None = None
    folder: Path = Path(".")

    def points(self) -> list[dict]:
        """Every combination of the varied settings, as {key: value}."""
        return [dict(zip((v.key for v in self.vary), values))
                for values in product(*(v.values for v in self.vary))]

    def plan(self, point: dict) -> Plan:
        tables = copy.deepcopy({"network": self.network, "rule": self.rule, "start": self.start})
        for key, value in point.items():
            _assign(tables, key, value)
        kind, settings = _kind(tables["network"], NETWORKS, "network")
        network = _build(kind, settings, "network")
        rule, settings = _kind(tables["rule"], RULES, "rule")
        settings = _values(rule, settings, "rule")
        starts = tuple(_build(Start, s, f"start.{i}") for i, s in enumerate(tables["start"]))
        for i, s in enumerate(starts):
            where = f"start.{i}"
            if s.count < 0 or not 0 <= s.step <= self.max_steps:
                raise ScenarioError(f"{where}: count and step must be 0 or more, step at most max_steps")
            if s.place not in PLACES:
                raise ScenarioError(f"{where}.place: use one of {', '.join(PLACES)}")
            if s.state and s.state not in rule.states:
                raise ScenarioError(f"{where}.state: {rule.__name__} has {', '.join(rule.states)}")
        try:  # wrong values show up here, before any run
            rule(**{k: draw_values(v, 100, np.random.default_rng(0), k) for k, v in settings.items()})
        except ValueError as error:
            raise ScenarioError(f"rule: {error}") from None
        return Plan(network, rule, settings, starts)


def draw_values(value, n: int, rng: np.random.Generator, where: str = "value"):
    """Turn a setting into one value per node.

    A number stays a number. {base, share, add} gives `add` more to a random share of the
    nodes. {mix = {"1" = 0.05, "2" = 0.95}} gives exact shares of nodes each value.
    """
    if not isinstance(value, dict):
        return value
    order = rng.permutation(n)
    if set(value) == {"mix"}:
        mix = value["mix"]
        if not isinstance(mix, dict) or not mix:
            raise ValueError(f"{where}.mix must be a table of value = share")
        try:
            numbers = [float(k) for k in mix]
        except ValueError:
            raise ValueError(f"{where}.mix: every name must be a number") from None
        shares = list(mix.values())
        if any(not _is_number(s) or s < 0 for s in shares) or not math.isclose(sum(shares), 1):
            raise ValueError(f"{where}.mix: shares must add up to 1")
        if all(x.is_integer() for x in numbers):
            numbers = [int(x) for x in numbers]
        cuts = np.rint(np.cumsum(shares) * n).astype(int)
        out = np.empty(n, dtype=np.asarray(numbers).dtype)
        out[order] = np.repeat(numbers, np.diff(cuts, prepend=0))
        return out
    if set(value) == {"base", "share", "add"}:
        if not all(_is_number(v) for v in value.values()) or not 0 <= value["share"] <= 1:
            raise ValueError(f"{where}: base, share and add must be numbers, share between 0 and 1")
        out = np.full(n, value["base"])
        out = out.astype(np.result_type(out, np.asarray(value["add"])))
        # The same random order for every share, so a larger share keeps the same nodes.
        out[order[: round(value["share"] * n)]] += value["add"]
        return out
    raise ValueError(f"{where}: use a number, {{base, share, add}} or {{mix}}")


def load(path) -> Scenario:
    path = Path(path)
    try:
        return parse(tomllib.loads(path.read_text(encoding="utf-8")), path.parent)
    except tomllib.TOMLDecodeError as error:
        raise ScenarioError(f"{path}: {error}") from None


def parse(table: dict, folder: Path = Path(".")) -> Scenario:
    """Check a whole scenario, every tested setting included."""
    table = dict(table)
    if "folder" in table:
        raise ScenarioError("scenario: unknown setting 'folder'")
    for key, cls in (("report", Report), ("loop", Loop)):
        if key in table:
            table[key] = _build(cls, table[key], key)
    vary = table.pop("vary", [])
    if not isinstance(vary, list):
        raise ScenarioError("vary: write it as [[vary]]")
    table["vary"] = tuple(_build(Vary, v, f"vary.{i}") for i, v in enumerate(vary))
    scenario = _build(Scenario, {**table, "folder": folder}, "scenario")
    if scenario.runs < 1 or scenario.max_steps < 1 or scenario.seed < 0:
        raise ScenarioError("scenario: runs and max_steps must be positive, seed 0 or more")
    if not scenario.start:
        raise ScenarioError("scenario: add at least one [[start]]")
    if not 0 < scenario.report.cascade <= 1:
        raise ScenarioError("report.cascade: must be above 0 and at most 1")
    if scenario.report.when not in ("end", "ever", "horizon"):
        raise ScenarioError("report.when: use end, ever or horizon")
    if scenario.report.among not in ("outside", "others"):
        raise ScenarioError("report.among: use outside or others")
    keys = [v.key for v in scenario.vary]
    if len(set(keys)) != len(keys) or any(not v.values for v in scenario.vary):
        raise ScenarioError("vary: each key appears once and needs at least one value")
    plans = [scenario.plan(point) for point in scenario.points()]
    for plan in plans:
        if scenario.report.state and scenario.report.state not in plan.rule.states:
            raise ScenarioError(f"report.state: the rule has {', '.join(plan.rule.states)}")
        followed = scenario.report.state or plan.rule.states[1]
        if scenario.report.among == "outside" and any(
                s.place != "origin" for s in plan.starts
                if (s.state or plan.rule.states[1]) == followed):
            raise ScenarioError('report.among: these starters do not share one group, so "outside '
                                'the origin group" has no meaning; set report.among = "others"')
        if unknown := set(scenario.labels) - set(plan.rule.states):
            raise ScenarioError(f"labels: unknown state {', '.join(sorted(unknown))}")
        if scenario.loop:
            _check_loop(scenario.loop, plan)
    return scenario


def _check_loop(loop: Loop, plan: Plan) -> None:
    levels = loop.levels
    if any(isinstance(v, bool) or not isinstance(v, int) for v in levels) or not levels \
            or levels != sorted(set(levels)) or levels[0] < 0:
        raise ScenarioError("loop.levels: use increasing whole numbers")
    if len(plan.starts) != 1 or plan.starts[0].step or levels[-1] > plan.starts[0].count:
        raise ScenarioError("loop: needs one [[start]] at step 0, with count at least the last level")
    if plan.rule.permanent:
        raise ScenarioError("loop: needs a rule that lets nodes return to rest")


def _kind(table, registry, where):
    if not isinstance(table, dict) or "kind" not in table:
        raise ScenarioError(f"{where}: needs kind; known: {', '.join(sorted(registry))}")
    try:
        return registry.find(table["kind"]), {k: v for k, v in table.items() if k != "kind"}
    except KeyError as error:
        raise ScenarioError(f"{where}.kind: {error.args[0]}") from None


def _build(cls, table, where):
    try:
        return cls(**_values(cls, table, where))
    except ScenarioError:
        raise
    except ValueError as error:
        raise ScenarioError(f"{where}: {error}") from None


def _values(cls, table, where) -> dict:
    if not isinstance(table, dict):
        raise ScenarioError(f"{where}: must be a table")
    known = {f.name: f for f in fields(cls)}
    if unknown := set(table) - set(known):
        raise ScenarioError(f"{where}: unknown setting {sorted(unknown)[0]!r}; "
                            f"known: {', '.join(k for k in known if k != 'folder')}")
    for name, f in known.items():
        if name not in table:
            if f.default is MISSING and f.default_factory is MISSING:
                raise ScenarioError(f"{where}: missing setting {name!r}")
            continue
        if not _fits(table[name], f.type):
            raise ScenarioError(f"{where}.{name}: wrong type of value: {table[name]!r}")
    return dict(table)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _fits(value, kind) -> bool:
    if kind in (PerNodeInt, PerNodeFloat) and isinstance(value, dict):
        return True  # draw_values checks the inside
    if kind == PerNodeInt or kind is int:
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == PerNodeFloat or kind is float:
        return _is_number(value)
    return not isinstance(kind, type) or isinstance(value, kind)


def _assign(tables: dict, key: str, value) -> None:
    """Set `rule.threshold.share` or `start.0.step`. The setting must already exist."""
    *path, last = key.split(".")
    place = tables
    try:
        for part in path:
            place = place[int(part)] if isinstance(place, list) else place[part]
        if isinstance(place, list) or last not in place:
            raise KeyError(last)
    except (KeyError, ValueError, IndexError, TypeError):
        raise ScenarioError(f"vary: {key!r} is not set in the scenario") from None
    place[last] = value
