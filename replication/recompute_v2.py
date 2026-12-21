"""Recompute version 2 outcomes from edges and initial nodes. Standard library only.

    python -m replication.recompute_v2 results/v2-main

It must not import `social_matter`. It checks every network, runs the second
implementation, and repeats the exact tests and the Holm adjustment.
"""

import csv
import gzip
import sys
import tomllib
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, groupby
from math import factorial
from pathlib import Path

from replication.threshold import replicate


def read(path):
    with gzip.open(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def coin_p(a, b):
    """Exact two-sided p-value, as a sum of outcomes no more likely than (a, b)."""
    n = a + b
    weight = [Fraction(factorial(n), factorial(i) * factorial(n - i)) for i in range(n + 1)]
    return sum(w for w in weight if w <= weight[a]) / 2**n


def recompute(folder):
    folder = Path(folder)
    config = tomllib.loads((folder / "config.toml").read_text())
    design, errors = config["design"], []
    initial = {(r["experiment_id"], r["set_id"]): r for r in read(folder / "initial.csv.gz")}
    measured = {r["graph_id"]: r for r in read(folder / "graphs.csv.gz")}
    wanted = defaultdict(list)
    for r in read(folder / "runs.csv.gz"):
        if r["status"] == "ok":
            wanted[r["graph_id"]].append(r)
    results, checked = defaultdict(dict), 0
    # Edges are stored one network after another, so one network is held at a time.
    for gid, rows in groupby(read(folder / "edges.csv.gz"), key=lambda r: r["graph_id"]):
        links = [(int(r["a"]), int(r["b"])) for r in rows]
        n = int(wanted[gid][0]["n"])
        size, arm = n // design["groups"], wanted[gid][0]["arm"]
        contacts = {v: set() for v in range(n)}
        for a, b in links:
            contacts[a].add(b)
            contacts[b].add(a)
        seen, queue = {0}, [0]
        for v in queue:
            new = contacts[v] - seen
            seen |= new
            queue += new
        crossing = sum(a // size != b // size for a, b in links) / len(links)
        triangles = sum(c in contacts[b] for v in contacts
                        for b, c in combinations([w for w in contacts[v] if w > v], 2))
        if len(seen) != n or any(len(c) != design["degree"] or v in c for v, c in contacts.items()):
            errors.append(f"{gid}: not simple, connected and regular")
        if abs(crossing - float(arm.split("-")[1])) > design["tolerance"]:
            errors.append(f"{gid}: cross share {crossing}")
        if triangles != int(measured[gid]["triangles"]):
            errors.append(f"{gid}: triangles {triangles}")
        for r in wanted.pop(gid):
            start = initial[r["experiment_id"], r["set_id"]]
            nodes = [int(v) for v in start["nodes"].split()]
            k = dict(enumerate(map(int, start["thresholds"]))) if start["thresholds"] else int(r["k"])
            history = replicate(range(n), links, nodes, k)
            origin = int(r["origin_group"])
            inside = sum(v // size == origin for v in history[-1])
            external = (len(history[-1]) - inside) / (n - size)
            outcome = ("cascade" if external >= 0.5 else
                       "border" if inside / size >= 0.9 else "ignition")
            same = (abs(float(r["external_share"]) - external) < 1e-9
                    and abs(float(r["origin_share"]) - inside / size) < 1e-9
                    and int(r["steps_to_stop"]) == len(history) - 1 and r["outcome"] == outcome)
            if not same or any(v // size != origin for v in nodes):
                errors.append(f"{gid} {r['experiment_id']}: outcome differs")
            results[r["experiment_id"], r["arm"]][r["set_id"]] = outcome
            checked += 1
    if wanted:
        errors.append(f"{len(wanted)} networks have no saved edges")
    return checked, results, errors, config


def check_tests(folder, results, plan):
    """Compare tests.csv with p-values computed here."""
    p, facts = [], []
    for t in plan["contrast"]:
        a, b = results[t["experiment"], t["first"]], results[t["experiment"], t["second"]]
        facts.append((t["id"], t["experiment"], t["first"], t["second"], len(a),
                      sum(a[s] == "cascade" != b[s] for s in a),
                      sum(b[s] == "cascade" != a[s] for s in a)))
        p.append(coin_p(*facts[-1][-2:]))
    for t in plan["failure_mode"]:
        values = list(results[t["experiment"], t["arm"]].values())
        ignition, border = values.count("ignition"), values.count("border")
        facts.append((t["id"], t["experiment"], t["arm"], None, ignition + border, ignition, border))
        p.append(coin_p(border, ignition))
    adjusted = [min(Fraction(1), max(q * sum(x >= q for x in p) for q in p if q <= own)) for own in p]
    with open(Path(folder) / "tests.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    saved = {r["test_id"]: r for r in rows}
    if len(saved) != len(rows) or set(saved) != {fact[0] for fact in facts}:
        return ["list"]
    # Matched by name, with counts and probabilities. Relative error only: a zero is wrong.
    close = lambda text, exact: abs(Fraction(text) - exact) <= exact / 10**5  # noqa: E731
    wrong = []
    for (name, experiment, first, second, sets, lost, won), a, b in zip(facts, p, adjusted):
        r = saved[name]
        same = (r["experiment_id"] == experiment and r["first"] == first
                and (second is None or r["second"] == second)
                and [int(r[c]) for c in ("sets", "only_first", "only_second")] == [sets, lost, won]
                and close(r["p_value"], a) and close(r["p_holm"], b))
        if not same:
            wrong.append(name)
    return wrong


def main():
    checked, results, errors, config = recompute(sys.argv[1])
    if "confirmatory" in config:
        errors += [f"test {t} differs" for t in check_tests(sys.argv[1], results, config["confirmatory"])]
    print(f"{checked} runs recomputed, {len(errors)} discrepancies")
    for e in errors[:20]:
        print(" ", e)
    return bool(errors) or not checked


if __name__ == "__main__":
    sys.exit(main())
