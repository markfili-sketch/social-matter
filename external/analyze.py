"""Confirmatory tests and figure of study 4. Reads files only.

    python -m external.analyze build/v4 figures/v4-main
"""

import sys
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from social_matter.paired import binomial_exact, holm, mcnemar, scientific, wilson

CONTRASTS = {"EXP-19": ("random groups, NetworkX", 0.10, 0.02, 0.70),
             "EXP-20-korea": ("real ties, Korean villages", 0.20, 0.05, 0.70),
             "EXP-20-brazil": ("real ties, Brazilian villages", 0.20, 0.05, 0.70)}
CONFIRMATORY = ("two or more against one", "curvature of adoption over share",
                "rank correlation of adoption with predicted_reach")


def summarize(runs):
    rows = []
    for (exp, share), part in runs.groupby(["experiment_id", "share"], sort=False):
        hits = int(part["outcome"].eq("cascade").sum())
        low, high = wilson(hits, len(part))
        rows.append({"experiment_id": exp, "share": share, "sets": len(part), "cascades": hits,
                     "border": int(part["outcome"].eq("border").sum()),
                     "ignition": int(part["outcome"].eq("ignition").sum()),
                     "cascade_share": hits / len(part), "ci_low": low, "ci_high": high})
    return pd.DataFrame(rows)


def confirm(runs, adoption):
    rows = []
    for exp, (_, middle, low, high) in CONTRASTS.items():
        wide = (runs[runs["experiment_id"].eq(exp)].assign(hit=lambda t: t["outcome"].eq("cascade"))
                .pivot(index="set_id", columns="share", values="hit"))
        for other in (low, high):
            result = mcnemar(wide[other], wide[middle])
            rows.append({"experiment_id": exp, "contrast": f"cascades at {middle:.0%} minus {other:.0%}",
                         "estimate": result["difference"],
                         "p_value": binomial_exact(result["only_first"],
                                                   result["only_first"] + result["only_second"]),
                         "predicted": result["difference"] > 0})
    for r in adoption[adoption["contrast"].isin(CONFIRMATORY)].itertuples():
        value = r.odds_ratio if r.experiment_id == "EXP-21" else r.estimate
        sign = {"EXP-21": value > 1}.get(r.experiment_id, value < 0 if "curv" in r.contrast else value > 0)
        rows.append({"experiment_id": f"{r.experiment_id}-{r.place}", "contrast": r.contrast,
                     "estimate": value, "p_value": Fraction(r.p_value), "predicted": sign})
    table = pd.DataFrame(rows)
    adjusted = holm(table["p_value"].tolist())
    table["supported"] = [bool(ok) and p < 0.05 for ok, p in zip(table["predicted"], adjusted)]
    table["p_value"] = [scientific(p) for p in table["p_value"]]  # some are too small for a float
    table["p_holm"] = [scientific(p) for p in adjusted]
    return table


def figure(summary, towns, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), layout="constrained")
    looks = [("#257de0", "o"), ("#f47230", "s"), ("#00b894", "^")]
    for (exp, (label, *_)), (color, mark) in zip(CONTRASTS.items(), looks):
        t = summary[summary["experiment_id"].eq(exp)]
        axes[0].fill_between(100 * t["share"], 100 * t["ci_low"], 100 * t["ci_high"], color=color, alpha=0.15, lw=0)
        axes[0].plot(100 * t["share"], 100 * t["cascade_share"], color=color, marker=mark, ms=5, label=label)
    axes[0].set_title("Simulated: runs with a cascade (%)", loc="left", fontsize=10)
    for (place, t), (color, mark) in zip(towns.groupby("place", sort=False), looks[1:]):
        axes[1].scatter(100 * t["share"], 100 * t["adopted"], color=color, marker=mark, s=28,
                        label=f"{place.capitalize()}, {len(t)} villages")
    axes[1].set_title("Real: people who adopted, by village (%)", loc="left", fontsize=10)
    for ax in axes:
        ax.set_ylim(0, 104)
        ax.set_xlim(0, 73)
        ax.set_xlabel("Ties between groups (%)", color="#666666", fontsize=9)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(colors="#666666", length=0, labelsize=9)
        ax.grid(axis="y", color="#e7e7e7", lw=0.8)
        ax.set_axisbelow(True)
        ax.legend(frameon=False, fontsize=8, loc="best")
    path.mkdir(parents=True, exist_ok=True)
    fig.savefig(path / "outside.png", dpi=200)


def main():
    folder, figures = Path(sys.argv[1]), Path(sys.argv[2])
    runs = pd.read_csv(folder / "simulated.csv.gz")
    summary = summarize(runs)
    tests = confirm(runs, pd.read_csv(folder / "adoption_tests.csv"))
    summary.to_csv(folder / "simulated_summary.csv", index=False, float_format="%.6g")
    tests.to_csv(folder / "tests.csv", index=False, float_format="%.6g")
    figure(summary, pd.read_csv(folder / "villages.csv"), figures)
    print(tests.to_string())


if __name__ == "__main__":
    main()
