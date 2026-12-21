"""Study 3 summaries, tests and figures. Reads files only.

    python analysis/analyze_v3.py results/v3-main figures/v3-main
"""

import sys
import tomllib
from math import sqrt
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from social_matter.paired import Z95, holm, scientific, sign_flip_exact, wilson

INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
BLUE, ORANGE = "#257de0", "#d9541a"


def summarize(runs: pd.DataFrame, graphs: pd.DataFrame) -> pd.DataFrame:
    ok = runs[runs["status"].eq("ok")].merge(
        graphs[["graph_id", "replaced", "accepted", "inner_edges", "inner_triangles", "triangles",
                "mean_distance"]], on="graph_id")
    rows = []
    for keys, part in ok.groupby(["experiment_id", "family", "share", "treatment"], sort=False):
        hits = int(part["outcome"].eq("cascade").sum())
        low, high = wilson(hits, len(part))
        rows.append({
            **dict(zip(("experiment_id", "family", "share", "treatment"), keys)), "sets": len(part),
            "cascades": hits, "border": int(part["outcome"].eq("border").sum()),
            "ignition": int(part["outcome"].eq("ignition").sum()),
            "cascade_share": hits / len(part), "ci_low": low, "ci_high": high,
            "filled_share": part["step_filled"].notna().mean(),
            "outside_share": part["step_outside"].notna().mean(),
            "median_step_outside": part["step_outside"].median(),
            "median_step_filled": part["step_filled"].median(),
            "median_step_cascade": part["step_cascade"].median(),
            "mean_first_wave": part["first_wave"].mean(),
            "mean_replaced": part["replaced"].mean(), "min_replaced": part["replaced"].min(),
            "max_replaced": part["replaced"].max(),
            "accepted_per_inner_edge": (part["accepted"] / part["inner_edges"]).mean(),
            "mean_triangles": part["triangles"].mean(), "mean_inner_triangles": part["inner_triangles"].mean(),
            "mean_distance": part["mean_distance"].mean(),
        })
    return pd.DataFrame(rows)


def contrasts(runs: pd.DataFrame, tests: list[dict]) -> pd.DataFrame:
    ok = runs[runs["status"].eq("ok")]
    starts = {row["id"]: row["initial"] for row in ok.attrs["experiments"]}
    ok = ok.assign(hit=ok["outcome"].eq("cascade").astype(int), start=ok["experiment_id"].map(starts))
    arms = {keys: part.set_index("set_id")["hit"]
            for keys, part in ok.groupby(["family", "start", "share", "treatment"])}
    rows = []
    for test in tests:
        table = pd.concat([w * arms[test["family"], test["initial"], share, name]
                           for (share, name), w in zip(test["arms"], test["weights"])], axis=1).dropna()
        d = table.sum(axis=1).astype(int)
        mean, error = d.mean(), d.std(ddof=1) / sqrt(len(d))
        rows.append({"test_id": test["id"], "role": test["role"], "family": test["family"],
                     "initial": test["initial"], "sets": len(d), "difference": mean,
                     "standard_error": error, "ci_low": mean - Z95 * error, "ci_high": mean + Z95 * error,
                     "p_value": sign_flip_exact(d)})
    second = [r for r in rows if r["role"] == "secondary"]
    adjusted = dict(zip((r["test_id"] for r in second), holm([r["p_value"] for r in second])))
    for r in rows:
        r["p_adjusted"] = scientific(adjusted.get(r["test_id"], r["p_value"]))
        r["p_value"] = scientific(r["p_value"])
    return pd.DataFrame(rows)


def _style(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c2c2c2")
    ax.tick_params(colors=MUTED, length=0, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def curves(summary, path):
    """Cascades with three starters, and the two steps they need."""
    three, whole = (summary[summary["experiment_id"].eq(e)] for e in ("EXP-13", "EXP-16"))
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.9), layout="constrained", sharey=True)
    panels = ((three, "cascade_share", "Cascade, 3 starters"),
              (three, "filled_share", "Step 1: origin group filled"),
              (whole, "cascade_share", "Step 2: a full group reaches the others"))
    for ax, (table, column, title) in zip(axes, panels):
        for name, colour, marker, label in (("base", BLUE, "o", "Base network"),
                                            ("replaced-0.8", ORANGE, "s", "80% of inner ties replaced")):
            t = table[table["treatment"].eq(name)].sort_values("share")
            if column == "cascade_share":
                ax.fill_between(100 * t["share"], 100 * t["ci_low"], 100 * t["ci_high"], color=colour,
                                alpha=.18, lw=0)
            ax.plot(100 * t["share"], 100 * t[column], color=colour, marker=marker, lw=2, ms=6,
                    markeredgecolor="white", label=label)
        _style(ax)
        ax.set_ylim(-2, 104)
        ax.set_title(title, loc="left", fontsize=10, color=INK)
        ax.set_xlabel("Cross-group ties (%)", color=MUTED)
    axes[0].set_ylabel("Runs (%)", color=MUTED)
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, ncols=2, fontsize=9,
               labelcolor=MUTED, loc="outside upper center")
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


NAMES = {"D": "3 starters, 80% replaced (primary)", "A1": "3 starters, fixed tries", "B1": "5 starters",
         "B2": "10 starters", "B3": "Unequal groups", "B4": "Unequal degrees", "Z": "Random start (control)"}


def effects(tests, path):
    t = tests[tests["test_id"].isin(NAMES)].iloc[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    for y, r in t.iterrows():
        colour = ORANGE if r["role"] == "primary" else MUTED if r["role"] == "control" else BLUE
        ax.plot([100 * r["ci_low"], 100 * r["ci_high"]], [y, y], color=colour, lw=2.5)
        ax.plot(100 * r["difference"], y, "o", color=colour, ms=8)
    ax.axvline(0, color=INK, lw=1)
    ax.set_yticks(range(len(t)), [NAMES[i] for i in t["test_id"]])
    _style(ax)
    ax.grid(axis="x", color=GRID)
    ax.set_xlabel("D: how much the step from 10% to 20% changes after inner ties change (points)", color=MUTED)
    fig.savefig(path, dpi=200, metadata={"Software": None})
    plt.close(fig)


def main() -> None:
    folder, figures = Path(sys.argv[1]), Path(sys.argv[2])
    config = tomllib.loads((folder / "config.toml").read_text())
    runs = pd.read_csv(folder / "runs.csv.gz")
    runs.attrs["experiments"] = config["experiment"]
    summary = summarize(runs, pd.read_csv(folder / "graphs.csv.gz"))
    summary.to_csv(folder / "summary.csv", index=False, float_format="%.6f", lineterminator="\n")
    tests = contrasts(runs, config["test"])
    tests.to_csv(folder / "tests.csv", index=False, float_format="%.12g", lineterminator="\n")
    figures.mkdir(parents=True, exist_ok=True)
    curves(summary, figures / "curves.png")
    effects(tests, figures / "effects.png")
    print(tests.drop(columns=["family", "initial"]).round(4).to_string(index=False))
    print(f"{len(runs)} runs, {int(runs['status'].eq('failed').sum())} failed")


if __name__ == "__main__":
    main()
