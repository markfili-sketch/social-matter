"""EXP-19 and EXP-20: the sweep of study 2 on networks we did not design (docs/protocol-v4.md).

    python -m external.simulated build/v4

EXP-19 draws random groups with the generator of NetworkX. EXP-20 takes the real ties
inside four real villages and swaps some of them for ties between villages, so every
person keeps the same number of contacts. CyNetDiff runs the rule, and the second
implementation of this repository must agree on every run.
"""

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from multiprocessing import get_context
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

from replication.threshold import replicate
from social_matter.design import classify

from .data import undirected, villages
from .outside import cynetdiff_run

SHARES = (0.02, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70)
SEED = 900000
K, STARTERS, DEGREE, SIZE, GROUPS = 2, 3, 8, 50, 4


def random_groups(rng):
    """One NetworkX network for each share: 8 contacts on average, no triangles by design."""
    groups = [i // SIZE for i in range(GROUPS * SIZE)]
    for share in SHARES:
        inside = DEGREE * (1 - share) / (SIZE - 1)
        across = DEGREE * share / (SIZE * (GROUPS - 1))
        graph = nx.random_partition_graph([SIZE] * GROUPS, inside, across, seed=int(rng.integers(2**31)))
        yield share, groups, list(graph.edges)


def joined_villages(all_villages, rng):
    """Four real villages, tied together step by step by swaps that keep every degree."""
    chosen = sorted(rng.choice(sorted(all_villages), GROUPS, replace=False).tolist())
    groups, edges = [], []
    for g, v in enumerate(chosen):
        shift = len(groups)
        edges += [(a + shift, b + shift) for a, b in undirected(all_villages[v])]
        groups += [g] * len(all_villages[v]["toa"])
    present, across = set(edges), 0
    for share in SHARES:
        for _ in range(200 * len(edges)):
            if across >= share * len(edges):
                break
            i, j = rng.integers(len(edges), size=2)
            (a, b), (c, d) = edges[i], edges[j]
            if rng.integers(2):
                c, d = d, c
            if groups[a] != groups[b] or groups[c] != groups[d] or groups[a] == groups[c]:
                continue
            new = tuple(sorted((a, c))), tuple(sorted((b, d)))
            if new[0] in present or new[1] in present:
                continue
            present -= {edges[i], edges[j]}
            present |= set(new)
            edges[i], edges[j] = new
            across += 2
        else:
            raise ValueError(f"share {share} not reached")
        yield share, groups, list(edges)


def one_set(sources, index):
    rows = []
    for number, (exp, source) in enumerate(sources.items()):
        rng = np.random.default_rng([SEED, number, index])
        origin = index % GROUPS
        made = random_groups(rng) if source is None else joined_villages(source, rng)
        initial = None
        for share, groups, edges in made:
            n, home = len(groups), [i for i, g in enumerate(groups) if g == origin]
            if initial is None:
                pick = np.random.default_rng([SEED, number, index, 1])
                initial = sorted(pick.choice(home, STARTERS, replace=False).tolist())
            shared = cynetdiff_run(n, edges, initial, [K] * n)
            if shared != replicate(range(n), edges, initial, K)[-1]:
                raise AssertionError(f"programs disagree: {exp} {index} {share}")
            inside = sum(groups[i] == origin for i in shared)
            outside = (len(shared) - inside) / (n - len(home))
            rows.append({"experiment_id": exp, "set_id": index, "share": share, "n": n,
                         "measured_share": sum(groups[a] != groups[b] for a, b in edges) / len(edges),
                         "origin_share": inside / len(home), "external_share": outside,
                         "outcome": classify(outside, inside / len(home))})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--sets", type=int, default=2000)
    args = parser.parse_args()
    sources = {"EXP-19": None, "EXP-20-korea": villages("kfamily"), "EXP-20-brazil": villages("brfarmers")}
    with ProcessPoolExecutor(os.cpu_count(), get_context("spawn")) as pool:
        parts = pool.map(partial(one_set, sources), range(args.sets), chunksize=8)
        table = pd.DataFrame([row for part in parts for row in part])
    args.output.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output / "simulated.csv.gz", index=False, float_format="%.6g",
                 compression={"method": "gzip", "mtime": 0})


if __name__ == "__main__":
    main()
