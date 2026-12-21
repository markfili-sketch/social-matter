"""Summaries and figures from saved results (SM18). Reads files only, never simulates.

    python analysis/analyze.py results/main figures

The outcome is the final external share. EXP-06 has no single origin group, so it
uses the final share among initially inactive nodes instead.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from social_matter.records import load
from social_matter.stats import RESAMPLES, bootstrap_mean

BOOTSTRAP_SEED = 424242
LARGE = 0.5  # a run is "large" when at least half of the denominator shared
COLOR = {"low": "#257de0", "high": "#f47230"}
NAME = {"low": "10% cross-group ties", "high": "50% cross-group ties"}
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"


def outcome(runs: pd.DataFrame) -> pd.Series:
    return runs["final_external_share"].fillna(runs["final_inactive_share"])


def pairs_table(runs: pd.DataFrame) -> pd.DataFrame:
    """One row per pair, without pairs that have a failed run."""
    ok = runs[runs["status"].eq("ok")].assign(outcome=outcome)
    wide = ok.pivot(index=["experiment_id", "pair_id"], columns="arm",
                    values=["outcome", "steps_to_stop"])
    wide.columns = [f"{a}_{b}" for a, b in wide.columns]
    wide = wide.astype(float).reset_index()
    wide["difference"] = wide["outcome_high"] - wide["outcome_low"]
    return wide


def summarize(runs: pd.DataFrame) -> pd.DataFrame:
    table = pairs_table(runs)
    rows = []
    for exp in runs["experiment_id"].drop_duplicates():
        t = table[table["experiment_id"].eq(exp)]
        r = runs[runs["experiment_id"].eq(exp)]
        low, high = t["outcome_low"] >= LARGE, t["outcome_high"] >= LARGE
        both = t[low & high]
        ci = bootstrap_mean(t["difference"], BOOTSTRAP_SEED) if len(t) > 1 else None
        rows.append({
            "experiment_id": exp,
            "pairs": len(t),
            "pairs_failed": r["pair_id"].nunique() - len(t),
            "denominator": "external nodes" if r["origin_group"].notna().all()
                           else "initially inactive nodes",
            "n": r["n"].iloc[0], "k": r["k"].iloc[0], "n_initial": r["n_initial"].iloc[0],
            "mean_low": t["outcome_low"].mean(),
            "mean_high": t["outcome_high"].mean(),
            "mean_difference": t["difference"].mean(),
            "ci_low": ci and ci.low, "ci_high": ci and ci.high, "ci_method": ci and ci.method,
            "sd_difference": t["difference"].std(),
            "stopped_at_once_low": (t["steps_to_stop_low"] == 0).mean(),
            "stopped_at_once_high": (t["steps_to_stop_high"] == 0).mean(),
            "large_both": (low & high).mean(),
            "large_only_low": (low & ~high).mean(),
            "large_only_high": (~low & high).mean(),
            "large_neither": (~low & ~high).mean(),
            "median_steps_low_if_large_both": both["steps_to_stop_low"].median(),
            "median_steps_high_if_large_both": both["steps_to_stop_high"].median(),
        })
    return pd.DataFrame(rows)


def _style(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.set_axisbelow(True)


def outcome_figure(runs, path):
    t = pairs_table(runs).query("experiment_id == 'EXP-03'")
    edges = np.linspace(0, 1, 11)
    fig, ax = plt.subplots(figsize=(7, 3.8), layout="constrained")
    for arm, shift in (("low", -0.021), ("high", 0.021)):
        counts, _ = np.histogram(t[f"outcome_{arm}"], edges)
        share = 100 * counts / len(t)
        bars = ax.bar(edges[:-1] + 0.05 + shift, share, 0.038, color=COLOR[arm], label=NAME[arm],
                      hatch="//" if arm == "high" else None, edgecolor="white", linewidth=0)
        for i in (0, 9):
            b = bars[i]
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.5, f"{share[i]:.0f}%",
                    ha="center", fontsize=8, color=INK)
    _style(ax)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_ylim(0, 108)
    ax.set_xticks(edges, [f"{100 * e:.0f}%" for e in edges])
    ax.set_xlabel("Final external share (nodes outside the origin group)", color=MUTED)
    ax.set_ylabel("Share of runs (%)", color=MUTED)
    ax.set_title(f"EXP-03: distribution of outcomes, {len(t)} pairs", loc="left", color=INK, fontsize=11)
    ax.legend(frameon=False, labelcolor=MUTED, fontsize=9, loc="upper center")
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def difference_figure(summary, path):
    s = summary[~summary["experiment_id"].isin(["EXP-01", "EXP-02"])].iloc[::-1]
    y = np.arange(len(s))
    fig, ax = plt.subplots(figsize=(7, 0.45 * len(s) + 1.5), layout="constrained")
    ax.axvline(0, color="#c2c2c2", linewidth=1)
    main = s["experiment_id"].eq("EXP-03")
    for mask, marker, color in ((main, "D", COLOR["low"]), (~main, "o", MUTED)):
        ax.hlines(y[mask], 100 * s["ci_low"][mask], 100 * s["ci_high"][mask], color=color, linewidth=2)
        ax.plot(100 * s["mean_difference"][mask], y[mask], marker, color=color, markersize=8,
                markeredgecolor="white")
    _style(ax)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_yticks(y, [f"{e}{' (main)' if m else ''}" for e, m in zip(s["experiment_id"], main)])
    ax.set_xlabel("Mean difference, 50% minus 10% cross-group ties (percentage points)", color=MUTED)
    ax.set_title("Paired differences with 95% bootstrap intervals", loc="left", color=INK, fontsize=11)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results", type=Path)
    parser.add_argument("figures", type=Path)
    args = parser.parse_args()
    runs, _ = load(args.results)
    summary = summarize(runs)
    summary.to_csv(args.results / "summary.csv", index=False, float_format="%.6f", lineterminator="\n")
    args.figures.mkdir(parents=True, exist_ok=True)
    outcome_figure(runs, args.figures / "outcomes.png")
    difference_figure(summary, args.figures / "differences.png")
    shown = summary[["experiment_id", "pairs", "pairs_failed", "mean_low", "mean_high",
                     "mean_difference", "ci_low", "ci_high", "ci_method"]]
    print(f"{RESAMPLES} resamples, seed {BOOTSTRAP_SEED}")
    print(shown.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
