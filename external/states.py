"""EXP-30: did laws spread between US states as the two-contact rule says? (docs/protocol-v6.md)

    python -m external.states build/v6            the real records
    python -m external.states build/v6 --pilot    invented records only

A state is at risk of adopting a policy after its first adoption anywhere and until its
last one. Exposure is the number of bordering states that adopted in an earlier year.
Odds ratios are Mantel-Haenszel, within policy, year and few or many borders.
"""

import argparse
import hashlib
import json
import os
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # small matrices: threads only slow it

import numpy as np
import pandas as pd

URL = "https://raw.githubusercontent.com/cran/NetworkInference/master/data/policies.RData"
SHA256 = "3b6191c47db63c4fb39bdca82cefc57723e1d03b538f58ba34123aa3128f0f13"
SEED = 930000
RESAMPLES = 10000
FIRST_YEAR = 1912  # the 48 contiguous states all exist
MANY = 5  # borders that count as many

BORDERS = """Alabama:Florida,Georgia,Mississippi,Tennessee
Arizona:California,Nevada,New Mexico,Utah
Arkansas:Louisiana,Mississippi,Missouri,Oklahoma,Tennessee,Texas
California:Nevada,Oregon
Colorado:Kansas,Nebraska,New Mexico,Oklahoma,Utah,Wyoming
Connecticut:Massachusetts,New York,Rhode Island
Delaware:Maryland,New Jersey,Pennsylvania
Florida:Georgia
Georgia:North Carolina,South Carolina,Tennessee
Idaho:Montana,Nevada,Oregon,Utah,Washington,Wyoming
Illinois:Indiana,Iowa,Kentucky,Missouri,Wisconsin
Indiana:Kentucky,Michigan,Ohio
Iowa:Minnesota,Missouri,Nebraska,South Dakota,Wisconsin
Kansas:Missouri,Nebraska,Oklahoma
Kentucky:Missouri,Ohio,Tennessee,Virginia,West Virginia
Louisiana:Mississippi,Texas
Maine:New Hampshire
Maryland:Pennsylvania,Virginia,West Virginia
Massachusetts:New Hampshire,New York,Rhode Island,Vermont
Michigan:Ohio,Wisconsin
Minnesota:North Dakota,South Dakota,Wisconsin
Mississippi:Tennessee
Missouri:Nebraska,Oklahoma,Tennessee
Montana:North Dakota,South Dakota,Wyoming
Nebraska:South Dakota,Wyoming
Nevada:Oregon,Utah
New Hampshire:Vermont
New Jersey:New York,Pennsylvania
New Mexico:Oklahoma,Texas
New York:Pennsylvania,Vermont
North Carolina:South Carolina,Tennessee,Virginia
North Dakota:South Dakota
Ohio:Pennsylvania,West Virginia
Oklahoma:Texas
Oregon:Washington
Pennsylvania:West Virginia
South Dakota:Wyoming
Tennessee:Virginia
Utah:Wyoming
Virginia:West Virginia"""

REGIONS = {
    "Northeast": "Connecticut,Maine,Massachusetts,New Hampshire,Rhode Island,Vermont,"
                 "New Jersey,New York,Pennsylvania",
    "Midwest": "Illinois,Indiana,Michigan,Ohio,Wisconsin,Iowa,Kansas,Minnesota,Missouri,"
               "Nebraska,North Dakota,South Dakota",
    "South": "Delaware,Florida,Georgia,Maryland,North Carolina,South Carolina,Virginia,"
             "West Virginia,Alabama,Kentucky,Mississippi,Tennessee,Arkansas,Louisiana,"
             "Oklahoma,Texas",
    "West": "Arizona,Colorado,Idaho,Montana,Nevada,New Mexico,Utah,Wyoming,California,"
            "Oregon,Washington",
}


def borders():
    pairs = []
    for line in BORDERS.splitlines():
        state, others = line.split(":")
        pairs += [(state, other) for other in others.split(",")]
    return pairs


REGION = {s: r for r, names in REGIONS.items() for s in names.split(",")}
STATES = sorted(REGION)
PLACE = {s: i for i, s in enumerate(STATES)}
MAP = np.zeros((len(STATES), len(STATES)), np.float32)
for _a, _b in borders():
    MAP[PLACE[_a], PLACE[_b]] = MAP[PLACE[_b], PLACE[_a]] = 1
DEGREE = MAP.sum(1).astype(int)
CLASS = (DEGREE >= MANY).astype(int)
REGION_OF = np.array([sorted(REGIONS).index(REGION[s]) for s in STATES])

STEPS = {"two or more against one": ((1, 1), (2, 99)), "one against none": ((0, 0), (1, 1)),
         "exactly two against one": ((1, 1), (2, 2))}


def fetch(folder=Path("build/outside-data")):
    path = folder / "policies.RData"
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(URL, timeout=60) as reply:
            path.write_bytes(reply.read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{path} is not the expected file")
    return path


def read():
    """Return the adoption years (policy by state, inf if never) and the policy table."""
    import rdata

    tables = rdata.read_rda(fetch())
    adopted, about = tables["policies"], tables["policies_metadata"]
    about = about[about["first_year"] >= FIRST_YEAR].sort_values("policy").reset_index(drop=True)
    row = {p: i for i, p in enumerate(about["policy"])}
    years = np.full((len(about), len(STATES)), np.inf)
    for state, policy, year in zip(adopted["statenam"], adopted["policy"], adopted["adopt_year"]):
        if policy in row and state in PLACE:
            years[row[policy], PLACE[state]] = year
    return years, about


class Records:
    """One column for each policy and year with an adoption after the first year.

    Years without an adoption add nothing to a Mantel-Haenszel ratio.
    """

    def __init__(self, years):
        self.policies = len(years)
        policy, year = [], []
        for p, row in enumerate(years):
            seen = np.unique(row[np.isfinite(row)])[1:]
            policy += [p] * len(seen)
            year += list(seen)
        self.policy = np.array(policy, int)
        t = years[self.policy].T  # state by column
        year = np.array(year, float)[None, :]
        self.before = (t < year).astype(np.float32)
        self.event = t == year
        self.at_risk = (t >= year) & (DEGREE >= 2)[:, None]
        self.width = len(self.policy)
        self.classes = []
        for c in (0, 1):
            rows = np.flatnonzero((CLASS == c) & (DEGREE >= 2))
            self.classes.append((rows, self.at_risk[rows], self.at_risk[rows] & self.event[rows]))

    def terms(self, order=None):
        """Numerator and denominator of each step, summed by policy.

        `order` moves every state's records to another place on the map.
        """
        order = np.arange(len(STATES)) if order is None else order
        # state i sits at place order[i]; its neighbours are those of that place
        near = MAP[np.ix_(order, order)]
        count = near @ self.before
        result = {}
        for name, (low, high) in STEPS.items():
            up, down = np.zeros(self.width), np.zeros(self.width)
            for rows, at_risk, event in self.classes:
                near_rows = count[rows]
                more = (near_rows >= high[0]) & (near_rows <= high[1])
                less = (near_rows >= low[0]) & (near_rows <= low[1])
                a, e = (more & event).sum(0), (less & event).sum(0)
                b, d = (more & at_risk).sum(0) - a, (less & at_risk).sum(0) - e
                total = np.maximum(a + b + e + d, 1)
                up += a * d / total
                down += b * e / total
            result[name] = (np.bincount(self.policy, up, self.policies),
                            np.bincount(self.policy, down, self.policies))
        return result


def log_ratio(pair):
    return float(np.log(pair[0].sum() / pair[1].sum()))


def shuffled(groups, rng):
    order = np.arange(len(groups))
    for g in np.unique(groups):
        who = np.flatnonzero(groups == g)
        order[who] = rng.permutation(who)
    return order


def two_sided(observed, null):
    null = np.asarray(null)
    low, high = np.sum(null <= observed + 1e-12), np.sum(null >= observed - 1e-12)
    return min(1.0, 2 * (min(low, high) + 1) / (len(null) + 1))


def analyze(years, rng, resamples=RESAMPLES):
    """The three tests of the protocol, plus the first step as a description."""
    records = Records(years)
    terms = records.terms()
    observed = {n: log_ratio(terms[n]) for n in STEPS}
    rows = []
    for test, groups in (("whole map", CLASS), ("inside regions", REGION_OF * 2 + CLASS)):
        null = {n: [] for n in STEPS}
        for _ in range(resamples):
            moved = records.terms(shuffled(groups, rng))
            for n in STEPS:
                null[n].append(log_ratio(moved[n]))
        for n, value in observed.items():
            rows.append({"test": test, "contrast": n, "odds_ratio": np.exp(value),
                         "null_median": np.exp(np.median(null[n])),
                         "low": np.exp(np.quantile(null[n], 0.025)),
                         "high": np.exp(np.quantile(null[n], 0.975)),
                         "p_value": two_sided(value, null[n])})
    second, first = "exactly two against one", "one against none"
    stacked = np.array([x for n in (second, first) for x in terms[n]])  # 4 by policies
    draws = []
    for _ in range(resamples):
        w = np.bincount(rng.integers(0, records.policies, records.policies),
                        minlength=records.policies)
        u2, d2, u1, d1 = stacked @ w
        draws.append(np.log(u2 / d2) - np.log(u1 / d1))
    draws = np.array(draws)
    tail = min(np.sum(draws <= 0), np.sum(draws >= 0))
    rows.append({"test": "second step against first", "contrast": "ratio of the odds ratios",
                 "odds_ratio": np.exp(observed[second] - observed[first]), "null_median": np.nan,
                 "low": np.exp(np.quantile(draws, 0.025)), "high": np.exp(np.quantile(draws, 0.975)),
                 "p_value": min(1.0, 2 * (tail + 1) / (resamples + 1))})
    return rows


def invented(kind, rng, policies=600, length=20):
    """Adoption years made up under a known mechanism, never from the real records."""
    years = np.full((policies, len(STATES)), np.inf)
    leaning = rng.normal(0, 0.4, len(STATES))
    for p in range(policies):
        regional = rng.normal(0, 0.7, 4)[REGION_OF] if kind == "regions alike" else 0
        logit = np.log(rng.uniform(0.01, 0.08)) + leaning + regional
        for t in range(length):
            count = MAP @ (years[p] < t).astype(np.float32)
            push = {"simple": 0.4 * count, "threshold": 0.8 * (count >= 2)}.get(kind, 0)
            chance = 1 / (1 + np.exp(-(logit + push)))
            new = ~np.isfinite(years[p]) & (rng.random(len(STATES)) < chance)
            years[p, new] = t
    return years


def _pilot(job):
    kind, i, resamples = job
    rng = np.random.default_rng([SEED, 99, i, len(kind)])
    return [{"mechanism": kind, "set": i, **r} for r in analyze(invented(kind, rng), rng, resamples)]


def pilot(output, sets=40, resamples=100):
    kinds = ("nothing", "regions alike", "simple", "threshold")
    jobs = [(k, i, resamples) for k in kinds for i in range(sets)]
    with ProcessPoolExecutor(4) as pool:
        table = pd.DataFrame([r for rows in pool.map(_pilot, jobs) for r in rows])
    table["above"] = (table.p_value < 0.05) & (table.odds_ratio > np.where(
        table.null_median.isna(), 1, table.null_median))
    summary = table.groupby(["mechanism", "test", "contrast"]).agg(
        sets=("set", "size"), median=("odds_ratio", "median"), above=("above", "mean"))
    summary.to_csv(output / "pilot.csv", float_format="%.4g")
    print(summary.to_string())


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if args.pilot:
        pilot(args.output)
        return
    years, about = read()
    rng = np.random.default_rng([SEED, 1])
    main_tests = pd.DataFrame(analyze(years, rng))
    main_tests.to_csv(args.output / "tests.csv", index=False, float_format="%.6g")
    parts = {"first adopted before 1980": about.first_year < 1980,
             "first adopted from 1980": about.first_year >= 1980,
             "without uniform laws": about.source != "Uniform Law"}
    rows = []
    for name, chosen in {"all": about.first_year > 0, **parts}.items():
        terms = Records(years[chosen.to_numpy()]).terms()
        rows.append({"policies": name, "number": int(chosen.sum()),
                     **{n: np.exp(log_ratio(terms[n])) for n in STEPS}})
    for state in STATES:
        kept = years.copy()
        kept[:, PLACE[state]] = np.nan  # neither at risk nor counted as a neighbour
        terms = Records(kept).terms()
        rows.append({"policies": f"all, without {state}", "number": len(years),
                     **{n: np.exp(log_ratio(terms[n])) for n in STEPS}})
    pd.DataFrame(rows).to_csv(args.output / "descriptive.csv", index=False, float_format="%.6g")
    records = Records(years)
    (args.output / "counts.json").write_text(json.dumps({
        "policies": len(years), "policy_years_with_adoption": records.width,
        "state_years_at_risk": int(records.at_risk.sum()),
        "adoptions_at_risk": int((records.at_risk & records.event).sum())}, indent=1) + "\n")
    print(main_tests.to_string())


if __name__ == "__main__":
    main()
