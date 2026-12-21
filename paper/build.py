"""Fill paper/template.md with numbers from saved results and write paper/paper.md.

Numbers are never typed by hand. A placeholder is {{EXPERIMENT.column|format}},
or {{v2:EXPERIMENT:ARM:column|format}} and {{v2:TEST:column|format}} for version 2.
"""

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {
    "pct": lambda v: f"{100 * v:.1f}%",
    "pct0": lambda v: f"{100 * v:.0f}%",
    "pp": lambda v: f"{100 * v:.1f}".replace("-0.0", "0.0").replace("-", "−"),
    "p": lambda v: "< 0.0001" if v < 1e-4 else f"{v:.4f}",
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

    matched = pd.read_csv(ROOT / "results" / "v2-main" / "graphs.csv.gz").set_index("graph_id")["triangles"]
    values["matched", "triangles"] = matched[matched.index.str.endswith("matched-0.10-0.50")].mean()
    values["matched", "goal"] = matched[matched.index.str.contains("-50-.*-lattice-0.50$")].mean()
    second = ROOT / "results" / "v2-main"
    v2 = {}
    for _, row in pd.read_csv(second / "summary.csv").iterrows():
        v2.update({f"{row['experiment_id']}:{row['arm']}:{c}": row[c] for c in row.index})
    for _, row in pd.read_csv(second / "tests.csv").iterrows():
        v2.update({f"{row['test_id']}:{c}": row[c] for c in row.index})

    def fill_v2(match):
        return FORMATS[match[2]](v2[match[1]])

    text = (ROOT / "paper" / "template.md").read_text()
    text = re.sub(r"\{\{v2:([\w:.-]+)\|(\w+)\}\}", fill_v2, text)
    return re.sub(r"\{\{([\w-]+)\.(\w+)(?:\|(\w+))?\}\}", fill, text)


if __name__ == "__main__":
    (ROOT / "paper" / "paper.md").write_text(build())
