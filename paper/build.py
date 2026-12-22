"""Fill paper/template.md with numbers from saved results and write paper/paper.md.

Numbers are never typed by hand. A placeholder is {{EXPERIMENT.column|format}},
or {{v2:EXPERIMENT:ARM:column|format}} and {{v2:TEST:column|format}} for study 2.
Study 3 uses {{v3:EXPERIMENT:SHARE:TREATMENT:column|format}} (or EXPERIMENT:FAMILY:SHARE:...
outside the main family) and {{v3:TEST:column|format}}.
"""

import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FORMATS = {
    "pct": lambda v: f"{100 * v:.1f}%",
    "pct0": lambda v: f"{100 * v:.0f}%",
    "pp": lambda v: f"{100 * v:.1f}".replace("-0.0", "0.0").replace("-", "−"),
    "p": lambda v: "< 0.0001" if v < 1e-4 else f"{v:.4f}",
    "two": lambda v: f"{v:,.2f}",
    "int": lambda v: f"{int(v):,}",
}


def references(text: str) -> str:
    """Number the cited sources in order of appearance and list them at the end."""
    entries = {}
    for block in re.split(r"\n@", (ROOT / "literature" / "references.bib").read_text())[1:]:
        fields = dict(re.findall(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", block))
        entries[re.match(r"\w+\{(REF-\d+)", block)[1]] = {k: plain(v) for k, v in fields.items()}
    cited = list(dict.fromkeys(re.findall(r"REF-\d+", text)))
    lines = []
    for number, code in enumerate(cited, 1):
        e = entries[code]
        people = [" ".join(reversed(name.split(", "))) for name in e["author"].split(" and ")]
        place = e.get("journal") or e.get("booktitle") or ""
        place += f" {e['volume']}" if "volume" in e else ""
        place += f", {e['pages'].replace('--', '–')}" if "pages" in e else ""
        link = f" https://doi.org/{e['doi']}" if "doi" in e else ""
        arxiv = re.search(r"arXiv:([\w./-]*\w)", e.get("note", ""))
        if arxiv and not link:
            link = f" https://arxiv.org/abs/{arxiv[1]}"
        lines.append(f"{number}. {', '.join(people)}. {e['title']}. {place + ' ' if place else ''}"
                     f"({e['year']}).{link}")
        text = text.replace(code, str(number))
    return text.replace("@@REFERENCES@@", "\n".join(lines))


def plain(value: str) -> str:
    value = re.sub(r"\{\\(['`])\{?\\?(\w)\}?\}", lambda m: unicodedata.normalize(
        "NFC", m[2] + {"'": "\u0301", "`": "\u0300"}[m[1]]), value)
    return value.replace("{", "").replace("}", "")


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

    third = ROOT / "results" / "v3-main"
    v3 = {}
    for _, row in pd.read_csv(third / "summary.csv").iterrows():
        family = "" if row["family"] == "lattice" else f"{row['family']}:"
        name = f"{row['experiment_id']}:{family}{row['share']:.2f}:{row['treatment']}"
        v3.update({f"{name}:{c}": row[c] for c in row.index})
    for _, row in pd.read_csv(third / "tests.csv").iterrows():
        v3.update({f"{row['test_id']}:{c}": row[c] for c in row.index})

    def fill_study(match):
        return FORMATS[match[3]]((v2 if match[1] == "v2" else v3)[match[2]])

    text = (ROOT / "paper" / "template.md").read_text()
    text = re.sub(r"\{\{(v[23]):([\w:.-]+)\|(\w+)\}\}", fill_study, text)
    return references(re.sub(r"\{\{([\w-]+)\.(\w+)(?:\|(\w+))?\}\}", fill, text))


if __name__ == "__main__":
    (ROOT / "paper" / "paper.md").write_text(build())
