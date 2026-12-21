"""Recompute study 3 from edges and initial nodes. Standard library only.

    python -m replication.recompute_v3 results/v3-main

It must not import `social_matter` or `graphdyn`. It checks that treated networks differ
from their base only inside groups, runs the second implementation of the rule, and
repeats the tests.
"""

import csv
import gzip
import sys
import tomllib
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import groupby
from math import comb, sqrt
from pathlib import Path

from replication.threshold import replicate


def read(path):
    csv.field_size_limit(10**7)
    with gzip.open(path, "rt", newline="") as f:
        yield from csv.DictReader(f)


def first(values, enough):
    return next((str(t) for t, v in enumerate(values) if enough(v)), "")


def check_set(job):
    """All networks and runs of one set. Returns (errors, outcomes)."""
    design, families, nets, graphs, runs, initial = job
    errors, outcomes, base = [], [], {}
    for name, text in nets:
        facts = graphs[name]
        sizes, degrees = (families[facts["family"]][c] for c in ("sizes", "degrees"))
        group = [g for g, size in enumerate(sizes) for _ in range(size)]
        links = {tuple(map(int, e.split("-"))) for e in text.split()}
        near = [set() for _ in group]
        for a, b in links:
            near[a].add(b)
            near[b].add(a)
        across = {(a, b) for a, b in links if group[a] != group[b]}
        inner = links - across
        seen, queue = {0}, [0]
        for v in queue:
            new = near[v] - seen
            seen |= new
            queue += new
        share, treatment = float(facts["share"]), facts["treatment"]
        if treatment == "base":
            base[facts["family"], share] = across, inner
        problems = {
            "size": len(links) != sum(s * d for s, d in zip(sizes, degrees)) // 2,
            "loop": any(a >= b for a, b in links),
            "degree": any(len(near[v]) != degrees[group[v]] for v in range(len(group))),
            "connected": len(seen) != len(group),
            "share": abs(len(across) / len(links) - share) > design["tolerance"],
        }
        old_across, old_inner = base[facts["family"], share]
        gone = Fraction(len(old_inner - inner), len(old_inner))
        problems["bridges"] = across != old_across
        problems["replaced"] = abs(float(gone) - float(facts["replaced"])) > 1e-12
        if treatment.startswith("replaced"):
            goal = float(treatment.split("-")[1])
            problems["intensity"] = not goal <= float(gone) + 1e-12 <= goal + 2.1 / len(old_inner)
        whole = [len({group[a], group[b], group[c]}) == 1
                 for a, b in links for c in near[a] & near[b] if c > b]
        problems["triangles"] = (len(whole), sum(whole)) != (
            int(facts["triangles"]), int(facts["inner_triangles"]))
        errors += [f"{name}: {p}" for p, bad in problems.items() if bad]
        for r in runs.get(name, ()):
            nodes = [int(v) for v in initial[r["experiment_id"]].split()]
            history = replicate(range(len(group)), sorted(links), nodes, int(r["k"]))
            origin = int(r["origin_group"])
            size = sizes[origin]
            inside = [Fraction(sum(group[v] == origin for v in now), size) for now in history]
            outside = [Fraction(sum(group[v] != origin for v in now), len(group) - size)
                       for now in history]
            outcome = ("cascade" if outside[-1] >= Fraction(1, 2) else
                       "border" if inside[-1] >= Fraction(9, 10) else "ignition")
            expected = [str(len(history) - 1), outcome,
                        str(len(history[min(1, len(history) - 1)]) - len(history[0])),
                        first(outside, lambda x: x > 0), first(inside, lambda x: x >= Fraction(9, 10)),
                        first(outside, lambda x: x >= Fraction(1, 2))]
            got = [r[c] for c in ("steps_to_stop", "outcome", "first_wave", "step_outside",
                                  "step_filled", "step_cascade")]
            if (got != expected or abs(float(r["external_share"]) - outside[-1]) > 1e-12
                    or abs(float(r["origin_share"]) - inside[-1]) > 1e-12
                    or any(group[v] != origin for v in nodes) or len(nodes) != int(r["n_initial"])):
                errors.append(f"{name} {r['experiment_id']}: outcome differs")
            outcomes.append((r["family"], int(r["n_initial"]) if len(nodes) < size else "group",
                             share, treatment, int(r["set_id"]), outcome == "cascade"))
    return errors, outcomes


def recompute(folder, workers=4):
    folder = Path(folder)
    config = tomllib.loads((folder / "config.toml").read_text())
    graphs, runs, initial = defaultdict(dict), defaultdict(lambda: defaultdict(list)), defaultdict(dict)
    for r in read(folder / "graphs.csv.gz"):
        graphs[r["set_id"]][r["graph_id"]] = r
    for r in read(folder / "initial.csv.gz"):
        initial[r["set_id"]][r["experiment_id"]] = r["nodes"]
    for r in read(folder / "runs.csv.gz"):
        if r["status"] == "ok":
            runs[r["set_id"]][r["graph_id"]].append(r)

    def jobs():
        for index, rows in groupby(read(folder / "edges.csv.gz"), lambda r: str(int(r["graph_id"].split("-")[1]))):
            yield (config["design"], config["family"], [(r["graph_id"], r["edges"]) for r in rows],
                   graphs[index], dict(runs[index]), initial[index])

    errors, hits, checked, sets = [], defaultdict(dict), 0, 0
    with ProcessPoolExecutor(workers) as pool:
        for some, outcomes in pool.map(check_set, jobs(), chunksize=8):
            errors += some
            sets += 1
            checked += len(outcomes)
            for *arm, index, hit in outcomes:
                hits[tuple(arm)][index] = hit
    if sets != config["design"]["sets"] or checked != sum(len(x) for r in runs.values() for x in r.values()):
        errors.append("some sets or runs have no edges")
    return checked, hits, errors, config


def tail(coins, seen):
    """Chance that fair coins of the given sizes add up to `seen` or more in size."""
    ones, twos = coins.count(1), coins.count(2)
    good = sum(comb(ones, i) * comb(twos, j) for i in range(ones + 1) for j in range(twos + 1)
               if abs(2 * i - ones + 2 * (2 * j - twos)) >= seen)
    return Fraction(good, 2 ** (ones + twos))


def check_tests(folder, hits, plan):
    facts = []
    for t in plan["test"]:
        rows = [hits[t["family"], t["initial"], s, name] for s, name in t["arms"]]
        d = [sum(w * r[i] for w, r in zip(t["weights"], rows)) for i in rows[0]]
        n, mean = len(d), sum(d) / len(d)
        error = sqrt(sum((x - mean) ** 2 for x in d) / (n - 1) / n)
        facts.append((t["id"], t["role"], n, mean, error, tail([abs(x) for x in d if x], abs(sum(d)))))
    second = [f[5] for f in facts if f[1] == "secondary"]
    with open(Path(folder) / "tests.csv", newline="") as f:
        saved = {r["test_id"]: r for r in csv.DictReader(f)}
    if set(saved) != {f[0] for f in facts}:
        return ["list"]
    wrong = []
    for name, role, n, mean, error, p in facts:
        own = p if role != "secondary" else min(
            Fraction(1), max(q * sum(x >= q for x in second) for q in second if q <= p))
        r = saved[name]
        near = lambda text, exact: abs(Fraction(text) - exact) <= exact / 10**5  # noqa: E731
        if (r["role"] != role or int(r["sets"]) != n or abs(float(r["difference"]) - mean) > 1e-9
                or abs(float(r["standard_error"]) - error) > 1e-9
                or not near(r["p_value"], p) or not near(r["p_adjusted"], own)):
            wrong.append(name)
    return wrong


def main():
    checked, hits, errors, config = recompute(sys.argv[1])
    if "test" in config:
        errors += [f"test {t} differs" for t in check_tests(sys.argv[1], hits, config)]
    print(f"{checked} runs recomputed, {len(errors)} discrepancies")
    for e in errors[:20]:
        print(" ", e)
    return bool(errors) or not checked


if __name__ == "__main__":
    sys.exit(main())
