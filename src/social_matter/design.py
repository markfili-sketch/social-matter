"""Version 2 experiments: many network arms per set, binary outcome (docs/protocol-v2.md).

    python -m social_matter.design configs/v2-pilot.toml results/v2-pilot

One set has one ring lattice seed, one origin group and one choice of initial nodes.
Its arms are networks on the same nodes, all with equal degrees:

- `lattice-S`: cross-group share S, reached by swaps from the ring lattices. Arms
  with a larger share continue from those with a smaller share.
- `matched-S-T`: starts from `lattice-S` and rewires only within-group edges until
  its triangle count matches `lattice-T`. Cross-group edges, and so the share S and
  every node's number of cross-group ties, stay exactly the same.
"""

import argparse
import gzip
import hashlib
import json
import os
import platform
import tomllib
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from importlib.metadata import version
from multiprocessing import get_context
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

from .engine import simulate
from .experiment import current_commit, initial_nodes
from .graphs import ATTEMPTS_PER_EDGE, MAX_RESTARTS, GenerationError, _graph, _swap, measures, ring_groups

CASCADE = 0.5  # external share that counts as a global cascade
FILLED = 0.9  # origin share that counts as a filled origin group
TRIANGLE_TOLERANCE = 0.05


def _triangles(contacts) -> int:
    return sum(len(contacts[a] & contacts[b]) for a in contacts for b in contacts[a] if a < b) // 3


def match_triangles(edges, groups, target: int, rng) -> list | None:
    """Rewire within-group edges until the triangle count first drops to `target`."""
    edges = list(edges)
    contacts = {v: set() for v in groups}
    for a, b in edges:
        contacts[a].add(b)
        contacts[b].add(a)
    count = _triangles(contacts)
    inside = {}
    for i, (a, b) in enumerate(edges):
        if groups[a] == groups[b]:
            inside.setdefault(groups[a], []).append(i)
    slots = [i for g in sorted(inside) for i in inside[g]]
    first = {g: slots.index(inside[g][0]) for g in inside}
    for _ in range(ATTEMPTS_PER_EDGE * len(edges)):
        if count <= target:
            return edges if count >= (1 - TRIANGLE_TOLERANCE) * target else None
        i = slots[int(rng.integers(len(slots)))]
        g = groups[edges[i][0]]
        j = slots[first[g] + int(rng.integers(len(inside[g])))]
        (a, b), (c, d) = edges[i], edges[j]
        if rng.integers(2):
            c, d = d, c
        if len({a, b, c, d}) < 4 or c in contacts[a] or d in contacts[b]:
            continue
        for x, y in ((a, b), (c, d)):
            contacts[x].discard(y)
            contacts[y].discard(x)
            count -= len(contacts[x] & contacts[y])
        for x, y in ((a, c), (b, d)):
            count += len(contacts[x] & contacts[y])
            contacts[x].add(y)
            contacts[y].add(x)
        edges[i], edges[j] = tuple(sorted((a, c))), tuple(sorted((b, d)))
    return None


def make_arms(seed: int, names, n_groups: int, size: int, degree: int, tolerance: float):
    """Return ({name: graph}, groups, restarts), or raise GenerationError."""
    n = n_groups * size
    groups = {i: i // size for i in range(n)}
    plan = {name: [float(x) for x in name.split("-")[1:]] for name in names}
    shares = sorted({s for values in plan.values() for s in values})
    for restart in range(MAX_RESTARTS + 1):
        rng = np.random.default_rng([seed, restart])
        edges, lattices = ring_groups(n_groups, size, degree), {}
        for share in shares:
            edges = edges and _swap(edges, groups, share, rng, 1)
            lattices[share] = edges
        if not edges:
            continue
        arms = {}
        for name in names:
            kind, values = name.split("-")[0], plan[name]
            if kind == "lattice":
                arms[name] = lattices[values[0]]
            elif kind == "matched":
                goal = sum(nx.triangles(_graph(lattices[values[1]], n)).values()) // 3
                arms[name] = match_triangles(lattices[values[0]], groups, goal, rng)
            else:
                raise ValueError(f"unknown arm: {name}")
        if not all(arms.values()):
            continue
        graphs = {name: _graph(e, n) for name, e in arms.items()}
        if all(nx.is_connected(g) for g in graphs.values()) and all(
            abs(sum(groups[a] != groups[b] for a, b in arms[name]) / len(edges) - plan[name][0])
            <= tolerance for name in names
        ):
            return graphs, groups, restart
    raise GenerationError(f"no valid set for seed {seed} after {MAX_RESTARTS} restarts")


def thresholds(groups, mix: dict, seed: int) -> dict[int, int]:
    """Give exact shares of nodes each threshold, in random order."""
    values = [int(k) for k, share in mix.items() for _ in range(round(share * len(groups)))]
    if len(values) != len(groups):
        raise ValueError("threshold shares must add up to all nodes")
    return dict(zip(groups, np.random.default_rng([seed, 1]).permutation(values).tolist()))


def classify(external: float, origin: float) -> str:
    if external >= CASCADE:
        return "cascade"
    return "border" if origin >= FILLED else "ignition"


def _run_set(config: dict, commit: str, index: int):
    design = config["design"]
    seed_graph, seed_initial = (config["seeds"][c] + index for c in ("graph", "initial"))
    runs, graph_rows, edge_rows, initial_rows = [], [], [], []
    # All arms of one group size come from one generation, so they form one matched set.
    names = {}
    for exp in config["experiment"]:
        known = names.setdefault(exp.get("group_size", design["group_size"]), [])
        known += [a for a in exp["arms"] if a not in known]
    built = {}
    for size, wanted in names.items():
        try:
            graphs, groups, restarts = make_arms(
                seed_graph, wanted, design["groups"], size, design["degree"], design["tolerance"])
        except GenerationError as error:
            built[size] = str(error)
            continue
        built[size] = graphs, groups
        for name, graph in graphs.items():
            graph_id = f"{config['stage']}-{size}-{index:04d}-{name}"
            graph_rows.append({"graph_id": graph_id, "restarts": restarts, **measures(graph, groups)})
            edge_rows += [(graph_id, a, b) for a, b in sorted(graph.edges)]
    origin = index % design["groups"]
    for exp in config["experiment"]:
        size = exp.get("group_size", design["group_size"])
        mix = exp.get("threshold_mix")
        base = {
            "experiment_id": exp["id"], "set_id": index, "seed_graph": seed_graph,
            "seed_initial": seed_initial, "n": design["groups"] * size,
            "k": "mixed" if mix else str(exp["k"]), "n_initial": exp["initial"],
            "origin_group": origin, "commit": commit,
        }
        if isinstance(built[size], str):
            runs += [{**base, "arm": arm, "status": "failed", "note": built[size]} for arm in exp["arms"]]
            continue
        graphs, groups = built[size]
        chosen = initial_nodes(groups, exp["initial"], "origin", origin, seed_initial)
        k = thresholds(groups, mix, seed_initial) if mix else exp["k"]
        initial_rows.append({
            "experiment_id": exp["id"], "set_id": index, "nodes": " ".join(map(str, chosen)),
            "thresholds": "".join(str(k[i]) for i in groups) if mix else "",
        })
        for arm in exp["arms"]:
            run = simulate(graphs[arm], chosen, k)
            inside = sum(groups[i] == origin for i in run.final.shared)
            external = (len(run.final.shared) - inside) / (run.n - size)
            runs.append({
                **base, "arm": arm, "graph_id": f"{config['stage']}-{size}-{index:04d}-{arm}",
                "external_share": external, "origin_share": inside / size,
                "steps_to_stop": run.final.index, "outcome": classify(external, inside / size),
                "status": "ok",
            })
    return runs, graph_rows, edge_rows, initial_rows


COLUMNS = ["experiment_id", "set_id", "arm", "graph_id", "seed_graph", "seed_initial", "n", "k",
           "n_initial", "origin_group", "external_share", "origin_share", "steps_to_stop",
           "outcome", "status", "note", "commit"]


def run_design(config: dict, commit: str, workers: int = 1) -> dict:
    task = partial(_run_set, config, commit)
    sets = range(config["design"]["sets"])
    if workers == 1:
        parts = list(map(task, sets))
    else:
        with ProcessPoolExecutor(workers, get_context("spawn")) as pool:
            parts = list(pool.map(task, sets, chunksize=4))
    runs, graphs, edges, initial = ([row for p in parts for row in p[i]] for i in range(4))
    return {
        "runs": pd.DataFrame(runs, columns=COLUMNS).astype({"steps_to_stop": "Int64"}),
        "graphs": pd.DataFrame(graphs),
        "edges": pd.DataFrame(edges, columns=["graph_id", "a", "b"]),
        "initial": pd.DataFrame(initial),
    }


def check(runs: pd.DataFrame, config: dict) -> None:
    """Raise when a run is missing, repeated or impossible."""
    expected = sum(len(e["arms"]) for e in config["experiment"]) * config["design"]["sets"]
    ok = runs[runs["status"].eq("ok")]
    problems = {
        "wrong number of runs": len(runs) != expected,
        "repeated run": runs.duplicated(["experiment_id", "set_id", "arm"]).any(),
        "share outside 0 to 1": not ok[["external_share", "origin_share"]].stack().between(0, 1).all(),
        "missing outcome": ok[["external_share", "outcome", "steps_to_stop"]].isna().any(axis=None),
        "failed run without a note": runs.loc[runs["status"].eq("failed"), "note"].isna().any(),
    }
    if found := [text for text, bad in problems.items() if bad]:
        raise ValueError("; ".join(found))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    args = parser.parse_args()
    text = args.config.read_bytes()
    config = tomllib.loads(text.decode())
    commit = current_commit()
    frames = run_design(config, commit, args.workers)
    check(frames["runs"], config)
    args.output.mkdir(parents=True, exist_ok=True)
    sums = {}
    for name, frame in frames.items():
        data = frame.to_csv(index=False, lineterminator="\n").encode()
        sums[name] = hashlib.sha256(data).hexdigest()
        (args.output / f"{name}.csv.gz").write_bytes(gzip.compress(data, mtime=0))
    (args.output / "config.toml").write_bytes(text)
    (args.output / "manifest.json").write_text(json.dumps({
        "commit": commit,
        "python": platform.python_version(),
        "packages": {p: version(p) for p in ("networkx", "numpy", "pandas")},
        "config_sha256": hashlib.sha256(text).hexdigest(),
        "sha256_uncompressed": sums,
        "rows": {name: len(frame) for name, frame in frames.items()},
        "failed_runs": int(frames["runs"]["status"].eq("failed").sum()),
        "note": "edges.csv.gz is not committed for version 2; rerun the configuration to rebuild it",
    }, indent=2) + "\n")
    print(f"{len(frames['runs'])} runs saved in {args.output}")


if __name__ == "__main__":
    main()
