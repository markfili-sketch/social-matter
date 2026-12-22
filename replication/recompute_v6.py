"""Count study 6 again, one state and one year at a time, with exact fractions.

    python -m replication.recompute_v6 build/v6

Written from docs/protocol-v6.md. It shares the data file and the list of borders with
external/states.py, and no other code. It repeats the odds ratios, not the p-values.
"""

import csv
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path


def odds_ratios(adoption, neighbours):
    """`adoption`: policy -> {state: year}. `neighbours`: state -> set of states."""
    steps = {"two or more against one": (lambda k: k >= 2, lambda k: k == 1),
             "one against none": (lambda k: k == 1, lambda k: k == 0),
             "exactly two against one": (lambda k: k == 2, lambda k: k == 1)}
    up, down = defaultdict(Fraction), defaultdict(Fraction)
    for when in adoption.values():
        for year in sorted(set(when.values()))[1:]:
            for many in (False, True):
                people = []
                for state, near in neighbours.items():
                    if len(near) < 2 or (len(near) >= 5) != many:
                        continue
                    if state in when and when[state] < year:
                        continue
                    k = sum(1 for other in near if other in when and when[other] < year)
                    people.append((k, when.get(state) == year))
                for name, (more, less) in steps.items():
                    a = sum(1 for k, new in people if more(k) and new)
                    b = sum(1 for k, new in people if more(k) and not new)
                    c = sum(1 for k, new in people if less(k) and new)
                    d = sum(1 for k, new in people if less(k) and not new)
                    if a + b + c + d:
                        up[name] += Fraction(a * d, a + b + c + d)
                        down[name] += Fraction(b * c, a + b + c + d)
    return {name: float(up[name] / down[name]) for name in steps if down[name]}


def main(folder):
    import rdata

    from external.states import borders, fetch

    tables = rdata.read_rda(fetch())
    neighbours = defaultdict(set)
    for a, b in borders():
        neighbours[a].add(b)
        neighbours[b].add(a)
    first = dict(zip(tables["policies_metadata"]["policy"], tables["policies_metadata"]["first_year"]))
    adoption = defaultdict(dict)
    rows = tables["policies"]
    for state, policy, year in zip(rows["statenam"], rows["policy"], rows["adopt_year"]):
        if first[policy] >= 1912 and state in neighbours:
            adoption[policy][state] = int(year)
    ours = odds_ratios(adoption, neighbours)
    with open(Path(folder) / "tests.csv") as f:
        saved = {r["contrast"]: float(r["odds_ratio"]) for r in csv.DictReader(f)}
    for name, value in ours.items():
        if abs(value - saved[name]) > 1e-5 * value:
            raise SystemExit(f"different: {name}: {value} against {saved[name]}")
    print("odds ratios agree:", {n: round(v, 4) for n, v in ours.items()})


if __name__ == "__main__":
    main(sys.argv[1])
