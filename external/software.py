"""EXP-18: repeat the runs of study 2 in software written by others (docs/protocol-v4.md).

    python -m external.software build/v4

Networks are rebuilt from the seeds of study 2. CyNetDiff repeats every run. NDlib is
much slower and repeats EXP-07 in the first sets only.
"""

import argparse
import json
import os
import tomllib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from multiprocessing import get_context
from pathlib import Path

import pandas as pd

from social_matter.design import make_arms

from .outside import cynetdiff_run, ndlib_run


def one_set(config, ndlib_sets, job):
    index, rows, starts = job
    design, count, problems = config["design"], Counter(), []
    built = {}
    for size in {n // design["groups"] for n in rows["n"]}:
        wanted = []
        for exp in config["experiment"]:
            if exp.get("group_size", design["group_size"]) == size:
                wanted += [a for a in exp["arms"] if a not in wanted]
        built[size] = make_arms(config["seeds"]["graph"] + index, wanted, design["groups"], size,
                                design["degree"], design["tolerance"])[0]
    for row in rows.itertuples():
        size = row.n // design["groups"]
        edges = list(built[size][row.arm].edges)
        nodes, digits = starts[row.experiment_id]
        initial = [int(i) for i in nodes.split()]
        needed = [int(c) for c in digits] if digits else [int(row.k)] * row.n
        final = {"cynetdiff": (cynetdiff_run(row.n, edges, initial, needed), None)}
        if index < ndlib_sets and row.experiment_id.startswith("EXP-07"):
            final["ndlib"] = ndlib_run(row.n, edges, initial, needed)
        for program, (shared, steps) in final.items():
            inside = sum(i // size == row.origin_group for i in shared)
            same = (abs(inside / size - row.origin_share) < 1e-9
                    and abs((len(shared) - inside) / (row.n - size) - row.external_share) < 1e-9
                    and steps in (None, row.steps_to_stop))
            count[program] += 1
            if not same:
                problems.append([program, row.experiment_id, index, row.arm])
    return count, problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--sets", type=int, default=2000)
    parser.add_argument("--ndlib-sets", type=int, default=200)
    args = parser.parse_args()
    saved = Path("results/v2-main")
    config = tomllib.loads((saved / "config.toml").read_text())
    runs = pd.read_csv(saved / "runs.csv.gz", low_memory=False)
    initial = pd.read_csv(saved / "initial.csv.gz", dtype=str, keep_default_na=False)
    starts = {}
    for r in initial.itertuples():
        starts.setdefault(int(r.set_id), {})[r.experiment_id] = (r.nodes, r.thresholds)
    jobs = [(i, part, starts[i]) for i, part in runs[runs["set_id"] < args.sets].groupby("set_id")]
    total, problems = Counter(), []
    with ProcessPoolExecutor(os.cpu_count(), get_context("spawn")) as pool:
        for count, found in pool.map(partial(one_set, config, args.ndlib_sets), jobs, chunksize=4):
            total += count
            problems += found
    args.output.mkdir(parents=True, exist_ok=True)
    report = {"runs_compared": dict(total), "different": len(problems), "examples": problems[:20]}
    (args.output / "software.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
