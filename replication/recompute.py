"""Recompute saved outcomes from edges and initial nodes (SM11, SM19).

Standard library only. It must not import `social_matter`. It rebuilds every
network from `edges.csv.gz`, checks it, runs the second implementation and
compares each value of `runs.csv` and `steps.csv`.

    python -m replication.recompute results/pilot
"""

import csv
import gzip
import random
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

from replication.threshold import replicate


def connected(nodes, contacts):
    seen, queue = {0}, [0]
    for v in queue:
        for w in contacts[v] - seen:
            seen.add(w)
            queue.append(w)
    return len(seen) == len(nodes)


def recompute(folder):
    """Return (runs checked, primary differences, list of discrepancies)."""
    folder = Path(folder)
    design = tomllib.loads((folder / "config.toml").read_text())["design"]
    edges = defaultdict(list)
    with gzip.open(folder / "edges.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            edges[row["graph_id"]].append((int(row["a"]), int(row["b"])))
    with open(folder / "initial.csv", newline="") as f:
        initial = {(r["experiment_id"], r["pair_id"]): [int(v) for v in r["nodes"].split()]
                   for r in csv.DictReader(f)}
    steps = defaultdict(list)
    with open(folder / "steps.csv", newline="") as f:
        for r in csv.DictReader(f):
            steps[r["run_id"]].append(tuple(int(r[c]) for c in
                                            ("step", "exposed_count", "shared_count", "new_shared_count")))
    errors, checked_graphs, outcome, checked = [], {}, defaultdict(dict), 0
    with open(folder / "runs.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if r["status"] != "ok":
            continue
        n, k, gid = int(r["n"]), int(r["k"]), r["graph_id"]
        size = n // design["groups"]
        links = edges[gid]
        if gid not in checked_graphs:
            contacts = {v: set() for v in range(n)}
            for a, b in links:
                contacts[a].add(b)
                contacts[b].add(a)
            if any(a == b for a, b in links) or len({frozenset(e) for e in links}) != len(links):
                errors.append(f"{gid}: loop or duplicate edge")
            if any(len(c) != design["degree"] for c in contacts.values()):
                errors.append(f"{gid}: wrong degree")
            if not connected(contacts, contacts):
                errors.append(f"{gid}: disconnected")
            share = sum(a // size != b // size for a, b in links) / len(links)
            target = design["cross_shares"][r["arm"] == "high"]
            if abs(share - target) > design["tolerance"]:
                errors.append(f"{gid}: cross share {share}")
            checked_graphs[gid] = contacts, share
        contacts, share = checked_graphs[gid]
        start = initial[r["experiment_id"], r["pair_id"]]
        history = replicate(range(n), links, start, k)
        final = history[-1]
        table, before = [], 0
        for t, state in enumerate(history):
            exposed = sum(not contacts[v].isdisjoint(state) for v in contacts)
            table.append((t, exposed, len(state), len(state) - before))
            before = len(state)
        if table != steps[r["run_id"]]:
            errors.append(f"{r['run_id']}: steps differ")
        expected = {
            "cross_edge_share": share,
            "final_share": len(final) / n,
            "final_inactive_share": (len(final) - len(start)) / (n - len(start)),
            "exposed_share": table[-1][1] / n,
            "groups_reached": len({v // size for v in final}),
            "steps_to_stop": len(history) - 1,
        }
        if r["origin_group"]:
            origin = int(r["origin_group"])
            if any(v // size != origin for v in start):
                errors.append(f"{r['run_id']}: initial node outside the origin group")
            expected["final_external_share"] = sum(v // size != origin for v in final) / (n - size)
        for column, value in expected.items():
            if abs(float(r[column]) - value) > 1e-9:
                errors.append(f"{r['run_id']}: {column} is {r[column]}, recomputed {value}")
        main = expected.get("final_external_share", expected["final_inactive_share"])
        outcome[r["experiment_id"], r["pair_id"]][r["arm"]] = main
        checked += 1
    differences = [v["high"] - v["low"] for (e, _), v in outcome.items() if e == "EXP-03"]
    return checked, differences, errors


def percentile_interval(values, resamples=10_000, seed=1):
    """Plain percentile bootstrap, a cross-check on the main BCa interval."""
    rng = random.Random(seed)
    n = len(values)
    means = sorted(sum(rng.choices(values, k=n)) / n for _ in range(resamples))
    return means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1]


def main():
    checked, differences, errors = recompute(sys.argv[1])
    print(f"{checked} runs recomputed, {len(errors)} discrepancies")
    for e in errors[:20]:
        print(" ", e)
    low, high = percentile_interval(differences)
    mean = sum(differences) / len(differences)
    print(f"EXP-03 mean difference {100 * mean:.2f} points, "
          f"percentile interval {100 * low:.2f} to {100 * high:.2f}, {len(differences)} pairs")
    return bool(errors) or not checked


if __name__ == "__main__":
    sys.exit(main())
