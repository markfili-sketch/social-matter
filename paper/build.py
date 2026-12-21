"""Fill paper/template.md with numbers from results/main and write paper/paper.md.

Numbers are never typed by hand. A placeholder is {{EXPERIMENT.column|format}}.
"""

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {
    "pct": lambda v: f"{100 * v:.1f}%",
    "pct0": lambda v: f"{100 * v:.0f}%",
    "pp": lambda v: f"{100 * v:.1f}".replace("-0.0", "0.0").replace("-", "−"),
    "int": lambda v: f"{int(v):,}",
}


def build() -> str:
    folder = ROOT / "results" / "main"
    values = {
        (row["experiment_id"], column): row[column]
        for _, row in pd.read_csv(folder / "summary.csv").iterrows() for column in row.index
    }
    for _, row in pd.read_csv(folder / "small_runs_exploratory.csv").iterrows():
        values[row["experiment_id"], f"small_{row['arm']}"] = row["small_runs"]
        values[row["experiment_id"], f"filled_{row['arm']}"] = row["filled_origin"]
    graphs = pd.read_csv(folder / "graphs.csv")
    kind = graphs["graph_id"].str.replace(r"^main-(\w+)-\d+-(\w+)$", r"\1-\2", regex=True)
    for name, row in graphs.groupby(kind)[["triangles", "mean_distance"]].mean().iterrows():
        values[name, "triangles"], values[name, "distance"] = row["triangles"], f"{row['mean_distance']:.2f}"

    def fill(match):
        value = values[match[1], match[2]]
        return FORMATS[match[3]](value) if match[3] else str(value)

    text = (ROOT / "paper" / "template.md").read_text()
    return re.sub(r"\{\{([\w-]+)\.(\w+)(?:\|(\w+))?\}\}", fill, text)


if __name__ == "__main__":
    (ROOT / "paper" / "paper.md").write_text(build())
