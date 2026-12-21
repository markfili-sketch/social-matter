"""Study 3: the same bridges between groups, different ties inside them.

    python -m social_matter.study3 configs/v3-pilot.toml results/v3-pilot

A set has one network seed, one origin group and one choice of initial nodes. Its base
networks have different cross-group shares. Each base network has treated copies, where
only ties inside groups were swapped (see shuffle.py):

- `tries`: a fixed number of tries for each edge of the network;
- `replaced-R`: swaps until a share R of the original inner edges is gone.

Every node keeps its number of neighbors, and its neighbors in other groups.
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

from graphdyn import Network, Seeding, Threshold, simulate

from .design import CASCADE, FILLED, classify
from .experiment import current_commit
from .graphs import MAX_RESTARTS, GenerationError, _swap, cross_share
from .shuffle import shuffle_inner

REDRAWS = 20  # new draws of one treatment when it breaks the network apart


def start_edges(family: dict, rng) -> list[tuple[int, int]]:
    """Ring lattices of any size and degree, or one random regular graph on all nodes."""
    sizes, degrees = family["sizes"], family["degrees"]
    if family["start"] == "random":
        graph = nx.random_regular_graph(degrees[0], sum(sizes), seed=int(rng.integers(2**32)))
        return sorted(tuple(sorted(e)) for e in graph.edges)
    edges, first = [], 0
    for size, degree in zip(sizes, degrees, strict=True):
        if degree % 2 or not 0 < degree < size:
            raise ValueError("degree must be even, positive and smaller than the group")
        edges += [tuple(sorted((first + i, first + (i + d) % size)))
                  for i in range(size) for d in range(1, degree // 2 + 1)]
        first += size
    return edges


def connected(near) -> bool:
    seen, queue = {0}, [0]
    for v in queue:
        new = near[v] - seen
        seen |= new
        queue += new
    return len(queue) == len(near)


def neighbours(n: int, edges) -> list[set]:
    near = [set() for _ in range(n)]
    for a, b in edges:
        near[a].add(b)
        near[b].add(a)
    return near


def base_networks(seed: int, family: dict, shares, tolerance: float):
    """{share: edges}, groups, restarts. One sequence of swaps gives all shares."""
    groups = [g for g, size in enumerate(family["sizes"]) for _ in range(size)]
    up = family["start"] == "lattice"
    for restart in range(MAX_RESTARTS + 1):
        rng = np.random.default_rng([seed, restart])
        edges, made = start_edges(family, rng), {}
        for share in sorted(shares, reverse=not up):
            edges = edges and _swap(edges, groups, share, rng, 1 if up else -1)
            made[share] = edges
        if edges and all(connected(neighbours(len(groups), e)) for e in made.values()) and all(
                abs(cross_share(e, groups) - s) <= tolerance for s, e in made.items()):
            return made, groups, restart
    raise GenerationError(f"no valid networks for seed {seed}")


def treat(edges, groups, name: str, settings: dict, key):
    """Apply one treatment. Returns (edges, facts for the networks table)."""
    if name == "base":
        inner = sum(groups[a] == groups[b] for a, b in edges)
        return edges, {"inner_edges": inner, "tries": 0, "accepted": 0, "replaced": 0.0, "redraws": 0}
    options = ({"tries": round(settings["tries_per_edge"] * len(edges))} if name == "tries" else
               {"replaced": float(name.split("-")[1]), "max_tries": settings["max_tries"]})
    for redraw in range(REDRAWS + 1):
        made = shuffle_inner(edges, groups, np.random.default_rng([*key, redraw]), **options)
        if made is None:
            raise GenerationError(f"{name}: target not reached")
        if connected(neighbours(len(groups), made.edges)):
            return made.edges, {"inner_edges": made.inner, "tries": made.tries,
                                "accepted": made.accepted, "replaced": made.replaced, "redraws": redraw}
    raise GenerationError(f"{name}: the network kept breaking apart")


def shape(near, groups) -> dict:
    """Triangles, triangles inside one group, and mean distance."""
    inside = total = 0
    for a, links in enumerate(near):
        for b in links:
            if a < b:
                for c in links & near[b]:
                    if b < c:
                        total += 1
                        inside += groups[a] == groups[b] == groups[c]
    n = len(near)
    masks = [sum(1 << w for w in links) for links in near]
    distance = 0
    for v in range(n):  # breadth first, with sets of nodes held as bits
        seen = front = 1 << v
        step = 0
        while front:
            step += 1
            reach = 0
            while front:
                low = front & -front
                reach |= masks[low.bit_length() - 1]
                front ^= low
            front = reach & ~seen
            seen |= front
            distance += step * front.bit_count()
    return {"triangles": total, "inner_triangles": inside, "mean_distance": distance / (n * (n - 1))}


def follow(network: Network, start, k: int, origin: int) -> dict:
    """Run the rule and keep when things happened. A time that never comes stays empty."""
    states = simulate(network, Threshold(k), [Seeding(start)], max_steps=network.n).states == 1
    home = network.groups == origin
    inside, outside = states[:, home].mean(axis=1), states[:, ~home].mean(axis=1)

    def first(reached):
        return int(reached.argmax()) if reached.any() else None

    return {
        "external_share": outside[-1], "origin_share": inside[-1],
        "steps_to_stop": len(states) - 1, "outcome": classify(outside[-1], inside[-1]),
        "first_wave": int(states[min(1, len(states) - 1)].sum()) - len(start),
        "step_outside": first(outside > 0), "step_filled": first(inside >= FILLED),
        "step_cascade": first(outside >= CASCADE),
    }


def _run_set(config: dict, commit: str, index: int):
    design = config["design"]
    seed_graph, seed_initial = (config["seeds"][c] + index for c in ("graph", "initial"))
    runs, nets, edge_rows, initial_rows = [], [], [], []
    for number, (family_name, family) in enumerate(config["family"].items()):
        plans = [e for e in config["experiment"] if e["family"] == family_name]
        if not plans:
            continue
        arms = sorted({(s, t) for e in plans for s in e["shares"] for t in e["treatments"]})
        origin = index % len(family["sizes"])
        head = {"set_id": index, "seed_graph": seed_graph, "seed_initial": seed_initial,
                "family": family_name, "origin_group": origin, "commit": commit}
        built, problem = {}, ""
        try:
            base, groups, restarts = base_networks(
                seed_graph, family, {s for s, _ in arms}, design["tolerance"])
            for share, name in arms:
                key = (seed_graph, 1 + number, round(1000 * share),
                       0 if "-" not in name else round(1000 * float(name.split("-")[1])))
                edges, facts = treat(base[share], groups, name, design, key)
                near = neighbours(len(groups), edges)
                graph_id = f"{config['stage']}-{index:05d}-{family_name}-{share:.2f}-{name}"
                nets.append({"graph_id": graph_id, "set_id": index, "family": family_name,
                             "share": share, "treatment": name, "restarts": restarts, **facts,
                             "cross_edge_share": cross_share(edges, groups), **shape(near, groups)})
                edge_rows.append((graph_id, " ".join(f"{a}-{b}" for a, b in sorted(edges))))
                built[share, name] = graph_id, Network.from_edges(len(groups), edges, groups=groups)
        except GenerationError as error:
            problem = str(error)
        members = [i for i, g in enumerate(
            g for g, size in enumerate(family["sizes"]) for _ in range(size)) if g == origin]
        order = np.random.default_rng(seed_initial).permutation(members).tolist()
        for plan in plans:
            start = sorted(order if plan["initial"] == "group" else order[: plan["initial"]])
            initial_rows.append({"experiment_id": plan["id"], "set_id": index,
                                 "nodes": " ".join(map(str, start))})
            for share in plan["shares"]:
                for name in plan["treatments"]:
                    row = {"experiment_id": plan["id"], **head, "share": share, "treatment": name,
                           "k": design["k"], "n_initial": len(start)}
                    if problem:
                        runs.append({**row, "status": "failed", "note": problem})
                    else:
                        graph_id, network = built[share, name]
                        runs.append({**row, "graph_id": graph_id, "status": "ok",
                                     **follow(network, start, design["k"], origin)})
    return runs, nets, edge_rows, initial_rows


COLUMNS = ["experiment_id", "set_id", "family", "share", "treatment", "graph_id", "seed_graph",
           "seed_initial", "k", "n_initial", "origin_group", "external_share", "origin_share",
           "steps_to_stop", "outcome", "first_wave", "step_outside", "step_filled", "step_cascade",
           "status", "note", "commit"]
WHOLE = ["steps_to_stop", "first_wave", "step_outside", "step_filled", "step_cascade"]


def run_study(config: dict, commit: str, workers: int = 1, keep_edges=lambda rows: None) -> dict:
    """Tables `runs`, `graphs` and `initial`. Edges are many, so they go to `keep_edges`."""
    task, sets = partial(_run_set, config, commit), range(config["design"]["sets"])
    tables = [], [], []

    def collect(parts):
        for runs, nets, edges, initial in parts:
            for table, rows in zip(tables, (runs, nets, initial)):
                table.extend(rows)
            keep_edges(edges)

    if workers == 1:
        collect(map(task, sets))
    else:
        with ProcessPoolExecutor(workers, get_context("spawn")) as pool:
            collect(pool.map(task, sets, chunksize=4))
    runs, nets, initial = tables
    return {"runs": pd.DataFrame(runs, columns=COLUMNS).astype(dict.fromkeys(WHOLE, "Int64")),
            "graphs": pd.DataFrame(nets), "initial": pd.DataFrame(initial)}


def check(runs: pd.DataFrame, config: dict) -> None:
    """Raise when the table does not hold exactly the planned runs."""
    planned = {(e["id"], i, s, t) for e in config["experiment"] for i in range(config["design"]["sets"])
               for s in e["shares"] for t in e["treatments"]}
    found = list(zip(runs["experiment_id"], runs["set_id"], runs["share"], runs["treatment"]))
    if len(found) != len(planned) or set(found) != planned:
        raise ValueError("the runs are not the planned ones")
    if runs.loc[runs["status"].eq("ok"), ["external_share", "outcome"]].isna().any(axis=None):
        raise ValueError("a finished run has no outcome")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    args = parser.parse_args()
    text, commit = args.config.read_bytes(), current_commit()
    config = tomllib.loads(text.decode())
    args.output.mkdir(parents=True, exist_ok=True)
    total = hashlib.sha256()
    with (args.output / "edges.csv.gz").open("wb") as raw, gzip.GzipFile(
            fileobj=raw, mode="wb", compresslevel=1, mtime=0, filename="") as file:
        def write(rows):
            data = "".join(f"{name},{edges}\n" for name, edges in rows).encode()
            total.update(data)
            file.write(data)

        write([("graph_id", "edges")])
        frames = run_study(config, commit, args.workers, write)
    check(frames["runs"], config)
    sums = {"edges": total.hexdigest()}
    for name, frame in frames.items():
        data = frame.to_csv(index=False, lineterminator="\n").encode()
        sums[name] = hashlib.sha256(data).hexdigest()
        (args.output / f"{name}.csv.gz").write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
    (args.output / "config.toml").write_bytes(text)
    (args.output / "manifest.json").write_text(json.dumps({
        "commit": commit, "python": platform.python_version(),
        "packages": {p: version(p) for p in ("networkx", "numpy", "pandas")},
        "config_sha256": hashlib.sha256(text).hexdigest(), "sha256_uncompressed": sums,
        "rows": {name: len(frame) for name, frame in frames.items()},
        "failed_runs": int(frames["runs"]["status"].eq("failed").sum()),
        "note": "edges.csv.gz is not committed; rerun the configuration to rebuild it",
    }, indent=2) + "\n")
    print(f"{len(frames['runs'])} runs saved in {args.output}")


if __name__ == "__main__":
    main()
