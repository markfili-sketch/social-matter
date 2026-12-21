"""Post hoc description of how runs stay small. Not part of the frozen protocol.

    python analysis/exploratory.py results/main

A run is small when under half of the external nodes shared. "Filled origin" means
that at least 90% of the origin group shared.
"""

import sys
from pathlib import Path

import pandas as pd

from social_matter.records import load


def small_runs(runs: pd.DataFrame, groups: int = 4) -> pd.DataFrame:
    r = runs[runs["status"].eq("ok") & runs["final_external_share"].lt(0.5)
             & ~runs["experiment_id"].isin(["EXP-01", "EXP-02"])].copy()
    size = r["n"] / groups
    inside = r["final_share"] * r["n"] - r["final_external_share"] * (r["n"] - size)
    r["filled"] = inside / size >= 0.9
    out = r.groupby(["experiment_id", "arm"], sort=True).agg(
        small_runs=("run_id", "size"), filled_origin=("filled", "sum"))
    return out.reset_index()


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    table = small_runs(load(folder)[0])
    table.to_csv(folder / "small_runs_exploratory.csv", index=False, lineterminator="\n")
    print(table.to_string(index=False))
