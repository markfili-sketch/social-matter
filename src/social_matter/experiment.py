"""Run every experiment of a configuration file and save results with provenance.

    python -m social_matter.experiment configs/pilot.toml results/pilot
"""

import argparse
import gzip
import hashlib
import json
import os
import platform
import subprocess
import tomllib
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from multiprocessing import get_context
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

from .engine import external_share, simulate
from .graphs import GenerationError, make_pair, measures
from .records import problems, schema

ROOT = Path(__file__).resolve().parents[2]
ARMS = ("low", "high")


def current_commit() -> str:
    """Commit of the code, marked when tracked files outside results/ have changes."""
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True
        ).stdout.strip()

    try:
        changed = git("status", "--porcelain", "--untracked-files=no", "--", ".", ":!results")
        return git("rev-parse", "HEAD") + ("-modified" if changed else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def initial_nodes(groups, count, placement, origin, seed) -> list[int]:
    rng = np.random.default_rng(seed)
    if placement == "origin":
        members = [i for i, g in groups.items() if g == origin]
        return sorted(rng.choice(members, size=count, replace=False).tolist())
    if placement == "spread":
        # As equal as possible across groups; the seed decides which groups get one more.
        labels = sorted(set(groups.values()))
        order = rng.permutation(labels).tolist()
        chosen = []
        for position, g in enumerate(order):
            size = count // len(labels) + (position < count % len(labels))
            members = [i for i, x in groups.items() if x == g]
            chosen += rng.choice(members, size=size, replace=False).tolist()
        return sorted(chosen)
    raise ValueError(f"unknown placement: {placement}")


def _run_index(config: dict, commit: str, index: int):
    """Run every experiment for one pair index. Indices are independent of each other."""
    design = config["design"]
    low, high = design["cross_shares"]
    runs, steps, graphs, edges, initials = [], [], [], [], []
    cache = {}
    seed_graph = config["seeds"]["graph"] + index
    seed_initial = config["seeds"]["initial"] + index
    for exp in config["experiment"]:
        if index >= exp.get("pairs", design["pairs"]):
            continue
        size = exp.get("group_size", design["group_size"])
        generator = exp.get("generator", "lattice")
        placement = exp.get("placement", "origin")
        pair_id = f"{config['stage']}-{generator}{size}-{index:04d}"
        if pair_id not in cache:
            try:
                pair = make_pair(seed_graph, low, high, design["groups"], size,
                                 design["degree"], design["tolerance"], generator)
            except GenerationError as error:
                pair = str(error)
            shares = {}
            if not isinstance(pair, str):
                for arm in ARMS:
                    graph = getattr(pair, arm)
                    m = measures(graph, pair.groups)
                    shares[arm] = m["cross_edge_share"]
                    graphs.append({"graph_id": f"{pair_id}-{arm}", "restarts": pair.restarts, **m})
                    edges += [(f"{pair_id}-{arm}", a, b) for a, b in sorted(graph.edges)]
            cache[pair_id] = pair, shares
        pair, shares = cache[pair_id]
        origin = index % design["groups"] if placement == "origin" else None
        chosen = None
        for arm in ARMS:
            run_id = f"{exp['id']}-{index:04d}-{arm}"
            row = {
                "run_id": run_id, "pair_id": pair_id, "experiment_id": exp["id"],
                "graph_id": f"{pair_id}-{arm}", "seed_graph": seed_graph,
                "seed_initial": seed_initial, "n": design["groups"] * size, "k": exp["k"],
                "n_initial": exp["initial"], "arm": arm, "origin_group": origin,
                "commit": commit,
            }
            if isinstance(pair, str):
                runs.append({**row, "status": "failed", "note": pair})
                continue
            if chosen is None:
                chosen = initial_nodes(pair.groups, exp["initial"], placement, origin, seed_initial)
                initials.append((exp["id"], pair_id, " ".join(map(str, chosen))))
            run = simulate(getattr(pair, arm), chosen, exp["k"])
            final = run.final
            runs.append({
                **row,
                "cross_edge_share": shares[arm],
                "final_external_share":
                    None if origin is None else external_share(run, pair.groups, origin),
                "final_share": run.final_share,
                "final_inactive_share": (len(final.shared) - len(chosen)) / (run.n - len(chosen)),
                "exposed_share": len(final.exposed) / run.n,
                "groups_reached": len({pair.groups[i] for i in final.shared}),
                "steps_to_stop": final.index,
                "status": "ok",
                "note": "no single origin group" if origin is None else None,
            })
            steps += [(run_id, s.index, len(s.exposed), len(s.shared), len(s.new))
                      for s in run.steps]
    return runs, steps, graphs, edges, initials


def run_config(config: dict, commit: str, workers: int = 1) -> dict:
    """Return runs, steps, graph measures, edges and initial nodes as data frames.

    The result does not depend on the number of workers.
    """
    design = config["design"]
    count = max(e.get("pairs", design["pairs"]) for e in config["experiment"])
    task = partial(_run_index, config, commit)
    if workers == 1:
        parts = list(map(task, range(count)))
    else:
        with ProcessPoolExecutor(workers, get_context("spawn")) as pool:
            parts = list(pool.map(task, range(count), chunksize=4))
    runs, steps, graphs, edges, initials = (
        [row for part in parts for row in part[i]] for i in range(5)
    )
    spec = schema("runs")["columns"]
    runs = pd.DataFrame(runs, columns=list(spec))
    return {
        "runs": runs.astype({c: "Int64" for c, r in spec.items() if r["type"] == "integer"}),
        "steps": pd.DataFrame(steps, columns=list(schema("steps")["columns"])),
        "graphs": pd.DataFrame(graphs),
        "edges": pd.DataFrame(edges, columns=["graph_id", "a", "b"]),
        "initial": pd.DataFrame(initials, columns=["experiment_id", "pair_id", "nodes"]),
    }


def save(frames: dict, folder, config_path, commit: str) -> None:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, frame in frames.items():
        data = frame.to_csv(index=False, lineterminator="\n").encode()
        # Checksums cover the uncompressed text, so they do not depend on zlib.
        files[name] = hashlib.sha256(data).hexdigest()
        if name == "edges":
            (folder / "edges.csv.gz").write_bytes(gzip.compress(data, mtime=0))
        else:
            (folder / f"{name}.csv").write_bytes(data)
    config_text = Path(config_path).read_bytes()
    (folder / "config.toml").write_bytes(config_text)
    manifest = {
        "config": {"path": Path(config_path).name, "sha256": hashlib.sha256(config_text).hexdigest()},
        "commit": commit,
        "python": platform.python_version(),
        "packages": {p: version(p) for p in ("networkx", "numpy", "pandas")},
        "groups": "node i belongs to group i // group_size",
        "sha256_uncompressed": files,
        "rows": {name: len(frame) for name, frame in frames.items()},
        "failed_runs": int(frames["runs"]["status"].eq("failed").sum()),
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config")
    parser.add_argument("output")
    parser.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    args = parser.parse_args()
    config = tomllib.loads(Path(args.config).read_text())
    commit = current_commit()
    frames = run_config(config, commit, args.workers)
    save(frames, args.output, args.config, commit)
    if found := problems(frames["runs"], frames["steps"]):
        raise SystemExit("invalid results:\n" + "\n".join(found))
    print(f"{len(frames['runs'])} runs saved in {args.output}")


if __name__ == "__main__":
    main()
