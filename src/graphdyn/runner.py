"""Run a scenario: every setting on the same random draws, results with provenance."""

import hashlib
import importlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from dataclasses import fields
from importlib.metadata import version
from math import sqrt
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

from .engine import Seeding, loop, simulate
from .scenario import Scenario, ScenarioError, draw_values, load

Z95 = 1.959963984540054
# One random stream for each purpose, so changing one setting leaves the others alone.
NETWORK, PLACES, VALUES, STEPS = range(4)


def stream(scenario: Scenario, run: int, purpose: int, part: int = 0) -> np.random.Generator:
    return np.random.default_rng([scenario.seed, run, purpose, part])


def place(network, starts, run: int, scenario: Scenario) -> tuple[list[list[int]], int]:
    """Choose starters. No node is chosen twice. Returns the lists and the origin group.

    Changing one group's count or step does not move the nodes of the groups before it.
    """
    labels = np.unique(network.groups)
    origin = int(labels[run % len(labels)])
    free = np.ones(network.n, dtype=bool)
    chosen = []
    for i, start in enumerate(starts):
        order = stream(scenario, run, PLACES, i).permutation(network.n)
        if start.place == "origin":
            order = order[network.groups[order] == origin]
        elif start.place == "outside":
            order = order[network.groups[order] != origin]
        elif start.place == "hubs":
            order = order[np.argsort(-network.reach[order], kind="stable")]
        nodes = order[free[order]][: start.count].tolist()
        if len(nodes) < start.count:
            raise ValueError(f"start.{i}: only {len(nodes)} nodes available for count {start.count}")
        free[nodes] = False
        chosen.append(nodes)
    return chosen, origin


def prepare(scenario: Scenario, plan, run: int, network=None):
    """Everything one run needs: network, rule, seedings, origin group."""
    if network is None:
        network = plan.network.build(stream(scenario, run, NETWORK), scenario.folder)
    # The stream of a setting is its place in the rule, not in the file, so the order of
    # lines in a scenario does not matter. New settings of a rule must go last.
    rule = plan.rule(**{
        field.name: draw_values(plan.rule_settings[field.name], network.n,
                                stream(scenario, run, VALUES, i), field.name)
        for i, field in enumerate(fields(plan.rule)) if field.name in plan.rule_settings})
    nodes, origin = place(network, plan.starts, run, scenario)
    seedings = [Seeding(chosen, rule.states.index(s.state) if s.state else 1, s.step, s.pinned)
                for chosen, s in zip(nodes, plan.starts)]
    return network, rule, seedings, origin


def counted_nodes(scenario: Scenario, network, seedings, origin) -> np.ndarray:
    """The nodes in the denominator of the reported share."""
    if scenario.report.among == "outside":
        counted = network.groups != origin
    else:
        counted = np.ones(network.n, dtype=bool)
        for seeding in seedings:
            counted[seeding.nodes] = False
    if not counted.any():
        raise ValueError("no node is left to count")
    return counted


def preflight(scenario: Scenario) -> None:
    """Prepare each tested setting once per origin group, to fail before a long run.

    It finds impossible numbers of starters, networks that cannot be built and rules that
    do not fit. Random networks of later runs can still fail to build.
    """
    for point in scenario.points():
        plan = scenario.plan(point)
        network, runs, run = None, 1, 0
        while run < runs:
            try:
                network, rule, seedings, origin = prepare(scenario, plan, run, network)
                if scenario.report.among == "others" and not scenario.loop:
                    counted_nodes(scenario, network, seedings, origin)
            except (ValueError, RuntimeError) as error:
                raise ScenarioError(f"setting {point or scenario.name}: {error}") from None
            groups = len(np.unique(network.groups))
            runs = min(scenario.runs, groups)
            run += 1
        if scenario.report.among == "outside" and groups < 2 and not scenario.loop:
            raise ScenarioError('report.among: the network has one group; set it to "others"')
        if scenario.loop and rule.lasting:
            raise ScenarioError("loop: with these settings nodes never return to rest")


def measure(scenario: Scenario, network, rule, seedings, origin, result) -> tuple[float, bool | None]:
    """External share of the followed state, and whether it is a cascade.

    A run cut by the step limit gives None, unless its cascade can no longer be undone.
    """
    report = scenario.report
    follow = rule.states.index(report.state) if report.state else 1
    counted = counted_nodes(scenario, network, seedings, origin)
    if report.when == "horizon":
        share = result.at(scenario.max_steps, follow, counted)
        return share, share >= report.cascade
    share = (result.ever if report.when == "ever" else result.share)(follow, counted)
    cascade = share >= report.cascade
    if result.stop == "limit" and not (cascade and (report.when == "ever" or rule.lasting)):
        return share, None
    return share, cascade


def _one_run(scenario: Scenario, run: int):
    runs, loops, networks = [], [], {}
    for index, point in enumerate(scenario.points()):
        plan = scenario.plan(point)
        network, rule, seedings, origin = prepare(scenario, plan, run, networks.get(plan.network))
        networks[plan.network] = network
        head = {"point": index, **point, "run": run}
        rng = stream(scenario, run, STEPS)
        if scenario.loop:
            rows = loop(network, rule, seedings[0].nodes, scenario.loop.levels,
                        state=seedings[0].state, max_steps=scenario.max_steps, rng=rng)
            loops += [{**head, **row} for row in rows]
            continue
        result = simulate(network, rule, seedings, max_steps=scenario.max_steps, rng=rng)
        follow = rule.states.index(scenario.report.state) if scenario.report.state else 1
        external, cascade = measure(scenario, network, rule, seedings, origin, result)
        runs.append({
            **head, "stop": result.stop, "period": result.period, "steps": result.steps,
            **{f"share_{name}": result.share(s) for s, name in enumerate(rule.states) if s},
            "peak": float(result.curve(follow).max()), "external": external,
            "cascade": cascade,
        })
    return runs, loops


def _setup(modules):
    for module in modules:
        importlib.import_module(module)


def wilson(successes: int, n: int) -> tuple[float, float]:
    """95% interval for a proportion."""
    p, z2 = successes / n, Z95**2
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 * sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def summarize(runs: pd.DataFrame, keys: list[str], when: str = "end") -> pd.DataFrame:
    """One row per setting. With unresolved runs there is no single cascade share.

    Then `cascade_low` and `cascade_high` are the bounds C/N and (C+U)/N, the interval
    covers both, and means of final values are left empty.
    """
    rows = []
    for point, part in runs.groupby("point", sort=True):
        n, unknown = len(part), int(part["cascade"].isna().sum())
        sure = int(part["cascade"].eq(True).sum())
        low, high = wilson(sure, n)[0], wilson(sure + unknown, n)[1]
        cut = when != "horizon" and part["stop"].eq("limit").any()
        rows.append({
            "point": point, **{k: part[k].iloc[0] for k in keys}, "runs": len(part),
            "cascades": sure, "unresolved": unknown,
            "cascade_share": None if unknown else sure / n,
            "cascade_low": sure / n, "cascade_high": (sure + unknown) / n,
            "ci_low": low, "ci_high": high,
            **{f"mean_{c}": None if cut else part[c].mean() for c in part if c.startswith("share_")},
            "mean_peak": part["peak"].mean(), "median_steps": part["steps"].median(),
            "cycles": int(part["stop"].eq("cycle").sum()),
            "unfinished": int(part["stop"].eq("limit").sum()),
        })
    return pd.DataFrame(rows)


def run_scenario(scenario: Scenario, workers: int = 1, modules=()) -> dict[str, pd.DataFrame]:
    """Return tables `runs` and `summary`, or `loops` and `loop_summary` for a loop.

    `modules` are imported in each worker, to register networks and rules there.
    """
    preflight(scenario)
    if workers > 1:
        with ProcessPoolExecutor(workers, get_context("spawn"), _setup, (modules,)) as pool:
            parts = list(pool.map(_one_run, [scenario] * scenario.runs, range(scenario.runs),
                                  chunksize=max(1, scenario.runs // (8 * workers))))
    else:
        parts = [_one_run(scenario, run) for run in range(scenario.runs)]
    keys = [v.key for v in scenario.vary]
    if scenario.loop:
        frame = pd.DataFrame([row for _, rows in parts for row in rows])
        frame["cut"] = frame["stop"].eq("limit")
        means = (frame.groupby(["point", *keys, "direction", "level"], sort=True)
                 .agg(runs=("share", "size"), unfinished=("cut", "sum"), mean_share=("share", "mean"))
                 .reset_index())
        means.loc[means["unfinished"].gt(0), "mean_share"] = np.nan
        frame = frame.drop(columns="cut")
        return {"loops": frame, "loop_summary": means}
    frame = pd.DataFrame([row for rows, _ in parts for row in rows])
    frame = frame.sort_values(["point", "run"], ignore_index=True)
    return {"runs": frame, "summary": summarize(frame, keys, scenario.report.when)}


def save(path, output, workers: int = 1, modules=()) -> dict[str, pd.DataFrame]:
    """Run a scenario file and write tables, a copy of the file and a manifest."""
    path, output = Path(path), Path(output)
    scenario = load(path)
    tables = run_scenario(scenario, workers, modules)
    output.mkdir(parents=True, exist_ok=True)
    sums = {}
    for name, frame in tables.items():
        data = frame.to_csv(index=False, lineterminator="\n").encode()
        (output / f"{name}.csv").write_bytes(data)
        sums[f"{name}.csv"] = hashlib.sha256(data).hexdigest()
    text = path.read_bytes()
    (output / "scenario.toml").write_bytes(text)
    source = hashlib.sha256()
    for file in sorted(Path(__file__).parent.glob("*.py")):
        source.update(file.name.encode() + file.read_bytes())
    networks = [scenario.plan(point).network for point in scenario.points()]
    inputs = sorted({name for net in networks for name in getattr(net, "inputs", tuple)()})
    (output / "manifest.json").write_text(json.dumps({
        "scenario": scenario.name, "scenario_sha256": hashlib.sha256(text).hexdigest(),
        "input_sha256": {name: hashlib.sha256((scenario.folder / name).read_bytes()).hexdigest()
                         for name in inputs},
        "engine": {"version": version("social-matter"), "graphdyn_sha256": source.hexdigest()},
        "python": platform.python_version(),
        "packages": {p: version(p) for p in ("networkx", "numpy", "pandas")}, "sha256": sums,
    }, indent=2) + "\n")
    return tables
