"""Version 2 summaries, confirmatory tests and figures. Reads files only.

    python analysis/analyze_v2.py results/v2-main figures/v2-main
"""

import sys
import tomllib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from social_matter.paired import binomial_exact, holm, mcnemar, scientific, wilson

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
OUTCOMES = {"cascade": ("#257de0", "At least half outside", None),
            "border": ("#f47230", "Origin group filled, less than half outside", "//"),
            "ignition": ("#00b894", "Neither", "..")}


def summarize(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (exp, arm), part in runs[runs["status"].eq("ok")].groupby(["experiment_id", "arm"], sort=False):
        count = part["outcome"].value_counts()
        cascades = int(count.get("cascade", 0))
        low, high = wilson(cascades, len(part))
        steps = part.loc[part["outcome"].eq("cascade"), "steps_to_stop"]
        rows.append({
            "experiment_id": exp, "arm": arm, "sets": len(part), "cascades": cascades,
            "border": int(count.get("border", 0)), "ignition": int(count.get("ignition", 0)),
            "cascade_share": cascades / len(part), "ci_low": low, "ci_high": high,
            "mean_external_share": part["external_share"].mean(),
            "median_steps_if_cascade": steps.median(),
        })
    return pd.DataFrame(rows)


def confirm(runs: pd.DataFrame, plan: dict) -> pd.DataFrame:
    """Run every preset contrast, then adjust all p-values together (Holm)."""
    ok = runs[runs["status"].eq("ok")]
    rows = []
    for test in plan["contrast"]:
        part = ok[ok["experiment_id"].eq(test["experiment"])]
        wide = part.assign(hit=part["outcome"].eq("cascade")).pivot(
            index="set_id", columns="arm", values="hit")[[test["first"], test["second"]]].dropna()
        rows.append({"test_id": test["id"], "experiment_id": test["experiment"],
                     "first": test["first"], "second": test["second"],
                     **mcnemar(wide[test["first"]], wide[test["second"]])})
    for test in plan["failure_mode"]:
        part = ok[ok["experiment_id"].eq(test["experiment"]) & ok["arm"].eq(test["arm"])]
        count = part["outcome"].value_counts()
        border, ignition = int(count.get("border", 0)), int(count.get("ignition", 0))
        total = border + ignition
        low, high = wilson(border, total) if total else (np.nan, np.nan)
        rows.append({"test_id": test["id"], "experiment_id": test["experiment"],
                     "first": test["arm"], "second": "border among runs without a cascade",
                     "sets": total, "only_first": ignition, "only_second": border,
                     "difference": border / total if total else np.nan, "ci_low": low, "ci_high": high,
                     "p_value": None})
    table = pd.DataFrame(rows)
    # Exact fractions until the last moment: the smallest values do not fit in a float.
    exact = [binomial_exact(int(b), int(a + b)) for a, b in zip(table["only_first"], table["only_second"])]
    table["p_value"] = [scientific(p) for p in exact]
    table["p_holm"] = [scientific(p) for p in holm(exact)]
    return table


def _style(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_ylim(0, 104)


def _sweep(summary, exp):
    t = summary[summary["experiment_id"].eq(exp)]
    return t.assign(share=100 * t["arm"].str.split("-").str[1].astype(float)).sort_values("share")


def sweep_figure(summary, path):
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.7), layout="constrained", sharey=True)
    panels = [("k = 2", "EXP-07-initial{}", (3, 5, 10)), ("k = 3", "EXP-11-initial{}", (10, 15, 20)),
              ("Mixed k (5% one, 90% two, 5% three)", "EXP-12-initial{}", (1, 3, 5))]
    for ax, (title, pattern, counts) in zip(axes, panels):
        for count, color, marker in zip(counts, ("#257de0", "#f47230", "#00b894"), "osD"):
            t = _sweep(summary, pattern.format(count))
            ax.fill_between(t["share"], 100 * t["ci_low"], 100 * t["ci_high"], color=color, alpha=0.2, lw=0)
            ax.plot(t["share"], 100 * t["cascade_share"], color=color, marker=marker, markersize=6,
                    linewidth=2, markeredgecolor="white", label=f"{count} initial")
        _style(ax)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_xlabel("Cross-group ties (%)", color=MUTED)
        ax.legend(frameon=False, fontsize=8, labelcolor=MUTED, loc="best")
    axes[0].set_ylabel("Runs with a global cascade (%)", color=MUTED)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def outcome_figure(summary, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.9), layout="constrained", sharey=True)
    for ax, exp, title in zip(axes, ("EXP-07-initial3", "EXP-07-initial5"),
                              ("k = 2, 3 initial nodes", "k = 2, 5 initial nodes")):
        t = _sweep(summary, exp)
        x, base = np.arange(len(t)), np.zeros(len(t))
        for name, (color, label, hatch) in OUTCOMES.items():
            column = "cascades" if name == "cascade" else name
            height = 100 * (t[column] / t["sets"]).to_numpy()
            ax.bar(x, height, 0.7, bottom=base, color=color, label=label, hatch=hatch,
                   edgecolor="white", linewidth=1)
            base += height
        _style(ax)
        ax.set_xticks(x, [f"{s:.0f}" for s in t["share"]])
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_xlabel("Cross-group ties (%)", color=MUTED)
    axes[0].set_ylabel("Runs (%)", color=MUTED)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=9, labelcolor=MUTED,
               loc="outside upper center", ncols=3)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def main() -> None:
    folder, figures = Path(sys.argv[1]), Path(sys.argv[2])
    runs = pd.read_csv(folder / "runs.csv.gz")
    summary = summarize(runs)
    summary.to_csv(folder / "summary.csv", index=False, float_format="%.6f", lineterminator="\n")
    figures.mkdir(parents=True, exist_ok=True)
    sweep_figure(summary, figures / "sweep.png")
    outcome_figure(summary, figures / "failure-modes.png")
    plan = tomllib.loads((folder / "config.toml").read_text()).get("confirmatory")
    if plan:
        tests = confirm(runs, plan)
        tests.to_csv(folder / "tests.csv", index=False, float_format="%.6g", lineterminator="\n")
        print(tests.round(4).to_string(index=False))
    failed = int(runs["status"].eq("failed").sum())
    print(f"{len(runs)} runs, {failed} failed")


if __name__ == "__main__":
    main()
