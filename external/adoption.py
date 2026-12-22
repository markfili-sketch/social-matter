"""EXP-21 and EXP-22: what really spread in the villages (docs/protocol-v4.md).

    python -m external.adoption build/v4

EXP-21 asks whether people adopted sooner after two or more of the people they named had
adopted. EXP-22 asks whether villages with an intermediate share of ties between their
communities adopted more, and whether the rule predicts which villages adopted more.
Only totals for villages and tests are written, never rows about one person.
"""

import argparse
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

from replication.threshold import replicate

from .data import undirected, villages

SEED = 910000
PERMUTATIONS = 10000
DRAWS = 1000
NAMES = {"kfamily": "korea", "brfarmers": "brazil"}


def two_sided(observed, null) -> float:
    """Permutation p-value: twice the smaller tail, counting the observed value itself."""
    null = np.asarray(null)
    low, high = np.sum(null <= observed + 1e-12), np.sum(null >= observed - 1e-12)
    return min(1.0, 2 * (min(low, high) + 1) / (len(null) + 1))


class Exposure:
    """Yearly records of people who had not adopted yet, for one set of villages."""

    def __init__(self, data):
        self.toa, village, rows, cols, shift = [], [], [], [], 0
        for v, part in data.items():
            self.toa += [np.inf if t is None else t for t in part["toa"]]
            village += [v] * len(part["toa"])
            rows += [a + shift for a, _ in part["names"]]
            cols += [b + shift for _, b in part["names"]]
            shift += len(part["toa"])
        self.toa, self.village = np.array(self.toa, float), np.array(village)
        self.named = np.zeros((shift, shift), np.float32)
        self.named[rows, cols] = 1
        self.degree = self.named.sum(1)
        self.many = self.degree > np.median(self.degree)
        times = np.unique(self.toa[np.isfinite(self.toa)])
        self.times = times[1:]  # nobody can be exposed before the first year
        _, self.block = np.unique(np.c_[self.village, self.many], axis=0, return_inverse=True)

    def odds_ratio(self, toa, low, high):
        """Mantel-Haenszel odds ratio of adopting, exposure in `high` against `low`.

        Strata: village, year, and many or few people named. Exposure is the number of
        named people who had adopted in an earlier year.
        """
        before = toa[:, None] < self.times[None, :]
        count = self.named @ before.astype(np.float32)
        at_risk, event = ~before, toa[:, None] == self.times[None, :]
        enough = (self.degree >= 2)[:, None]
        width = len(self.times)
        stratum = self.block[:, None] * width + np.arange(width)[None, :]
        cells = []
        for (a, b) in (high, low):
            chosen = at_risk & enough & (count >= a) & (count <= b)
            for happened in (event, ~event):
                cells.append(np.bincount(stratum[chosen & happened],
                                         minlength=(self.block.max() + 1) * width).astype(float))
        a, b, c, d = cells
        total = a + b + c + d
        ok = total > 0
        up, down = np.sum(a[ok] * d[ok] / total[ok]), np.sum(b[ok] * c[ok] / total[ok])
        return up / down if down else np.inf

    def shuffle(self, rng):
        """Exchange adoption years inside each village and class of number of names."""
        toa = self.toa.copy()
        for g in range(self.block.max() + 1):
            who = np.flatnonzero(self.block == g)
            toa[who] = toa[rng.permutation(who)]
        return toa


CONTRASTS = {"two or more against one": ((1, 1), (2, np.inf)),
             "one against none": ((0, 0), (1, 1))}


def exposure_tests(data, rng, permutations=PERMUTATIONS):
    records = Exposure(data)
    observed = {n: records.odds_ratio(records.toa, *c) for n, c in CONTRASTS.items()}
    null = {n: [] for n in CONTRASTS}
    for _ in range(permutations):
        toa = records.shuffle(rng)
        for n, c in CONTRASTS.items():
            null[n].append(records.odds_ratio(toa, *c))
    return [{"contrast": n, "odds_ratio": observed[n], "null_median": float(np.median(null[n])),
             "null_low": float(np.quantile(null[n], 0.025)), "null_high": float(np.quantile(null[n], 0.975)),
             "p_value": two_sided(observed[n], null[n])} for n in CONTRASTS]


def structure(data, rng, draws=DRAWS):
    """Measures of each village from its ties alone. Adoption is not read here."""
    rows = []
    for v, part in data.items():
        n, edges = len(part["toa"]), undirected(part)
        graph = nx.Graph()
        graph.add_nodes_from(range(n))
        graph.add_edges_from(edges)
        parts = nx.community.greedy_modularity_communities(graph)
        label = {i: g for g, members in enumerate(parts) for i in members}
        reach = [len(replicate(range(n), edges, rng.choice(n, 3, replace=False).tolist(), 2)[-1]) - 3
                 for _ in range(draws)]
        rows.append({"village": v, "people": n, "ties": len(edges), "mean_degree": 2 * len(edges) / n,
                     "communities": len(parts),
                     "share": sum(label[a] != label[b] for a, b in edges) / len(edges),
                     "predicted_reach": float(np.mean(reach)) / (n - 3)})
    return pd.DataFrame(rows)


def ranks(x):
    return pd.Series(x).rank().to_numpy()


def curvature(x, y):
    """Coefficients of y = a + b z + c z², with z the standardized x."""
    z = (x - x.mean()) / x.std()
    return np.linalg.lstsq(np.c_[np.ones_like(z), z, z**2], y, rcond=None)[0]


def village_tests(table, rng, permutations=PERMUTATIONS):
    x, y = table["share"].to_numpy(), table["adopted"].to_numpy()
    _, b, c = curvature(x, y)
    top = x.mean() - x.std() * b / (2 * c)
    null = [curvature(x, rng.permutation(y))[2] for _ in range(permutations)]
    rows = [{"contrast": "curvature of adoption over share", "estimate": c, "peak": top,
             "p_value": two_sided(c, null)}]
    for column in ("predicted_reach", "mean_degree"):
        r = ranks(table[column])
        s = ranks(y)
        rho = np.corrcoef(r, s)[0, 1]
        null = [np.corrcoef(r, rng.permutation(s))[0, 1] for _ in range(permutations)]
        rows.append({"contrast": f"rank correlation of adoption with {column}", "estimate": rho,
                     "p_value": two_sided(rho, null)})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    tests, tables = [], []
    for number, (source, place) in enumerate(NAMES.items()):
        rng = np.random.default_rng([SEED, number])
        data = villages(source)
        table = structure(data, rng)
        table["adopted"] = [np.mean([t is not None for t in part["toa"]]) for part in data.values()]
        tables.append(table.assign(place=place))
        tests += [{"experiment_id": "EXP-21", "place": place, **r} for r in exposure_tests(data, rng)]
        tests += [{"experiment_id": "EXP-22", "place": place, **r} for r in village_tests(table, rng)]
    args.output.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(tests).to_csv(args.output / "adoption_tests.csv", index=False, float_format="%.6g")
    pd.concat(tables).to_csv(args.output / "villages.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main()
