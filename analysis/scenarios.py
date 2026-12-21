"""Run, compare and draw the scenarios of scenarios/. Exploratory, no preset hypotheses.

    python analysis/scenarios.py run OUTPUT
    python analysis/scenarios.py compare SAVED NEW
    python analysis/scenarios.py figure RESULTS IMAGE
"""

import json
import os
import sys
from pathlib import Path

import pandas as pd

import social_matter.networks  # noqa: F401  (registers the grouped networks)
from graphdyn.runner import save

FILES = sorted((Path(__file__).resolve().parents[1] / "scenarios").glob("*.toml"))
BLUE, ORANGE, GREEN, INK, SOFT = "#257de0", "#d9541a", "#008a6e", "#191919", "#5c5c5c"


def run(output):
    for path in FILES:
        save(path, Path(output) / path.stem, os.cpu_count() or 1, ("social_matter.networks",))
        print(path.stem, "saved")


def compare(saved, new):
    for path in FILES:
        first, second = (json.loads((Path(d) / path.stem / "manifest.json").read_text())
                         for d in (saved, new))
        for key in ("scenario_sha256", "sha256"):
            if first[key] != second[key]:
                sys.exit(f"{path.stem}: {key} differs")
        print(path.stem, "identical")


def figure(results, image):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    def table(name, file="summary"):
        return pd.read_csv(Path(results) / name / f"{file}.csv")

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": SOFT, "text.color": INK, "font.family": "DejaVu Sans"})
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.6), layout="constrained")

    def line(ax, x, frame, colour, marker, label, dash="-"):
        ax.plot(x, 100 * frame["cascade_share"], dash, color=colour, marker=marker, lw=2, label=label)
        ax.fill_between(x, 100 * frame["ci_low"], 100 * frame["ci_high"], color=colour, alpha=.15, lw=0)

    ax, data = axes[0, 0], table("correction-delay")
    for echo, colour, marker in ((0, BLUE, "o"), (.5, ORANGE, "s"), (1, GREEN, "^")):
        part = data[data["rule.echo"].eq(echo)]
        line(ax, part["start.1.step"], part, colour, marker, f"repeats {echo:.0%} of the claim")
    ax.set(title="A late correction loses", xlabel="Step at which the correction starts",
           ylabel="Narrative cascades (%)", xticks=range(5))
    ax.legend(frameon=False, loc="lower right")

    ax, data = axes[0, 1], table("careful-readers")
    line(ax, 100 * data["rule.threshold.share"], data, BLUE, "o", "")
    ax.set(title="Careful readers help late, then fast",
           xlabel="People who need one more contact (%)", ylabel="Cascades (%)")

    ax, data = axes[1, 0], table("chance")
    for spread, colour, marker in ((.2, GREEN, "^"), (.1, BLUE, "o"), (.05, ORANGE, "s")):
        part = data[data["rule.spread"].eq(spread)]
        line(ax, 100 * part["network.cross_share"], part, colour, marker, f"{spread:.0%} per contact")
    ax.set(title="By chance, more ties help and then level off",
           xlabel="Ties between groups (%)", ylabel="Cascades (%)")
    ax.legend(frameon=False, loc="center right")

    ax, data = axes[1, 1], table("letting-go", "loop_summary")
    for share, colour, marker in ((.2, BLUE, "o"), (.5, ORANGE, "s")):
        for direction, dash in (("up", "-"), ("down", ":")):
            part = data[data["network.cross_share"].eq(share) & data["direction"].eq(direction)]
            ax.plot(part["level"], 100 * part["mean_share"], dash, color=colour, marker=marker, lw=2,
                    label=f"{share:.0%} ties, {'adding' if direction == 'up' else 'releasing'}")
    ax.set(title="The message outlives its starters", xlabel="Starters held active",
           ylabel="People repeating it (%)")
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, .1))
    for ax in axes.flat:
        ax.set_ylim(-3, 104)
        ax.grid(axis="y", color="#dcdcdc", lw=.7)
        ax.title.set_fontweight("bold")
    fig.savefig(image, dpi=160)


if __name__ == "__main__":
    {"run": run, "compare": compare, "figure": figure}[sys.argv[1]](*sys.argv[2:])
