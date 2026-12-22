import csv
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "paper"))
from build import build  # noqa: E402


def test_paper_matches_saved_results():
    assert (ROOT / "paper" / "paper.md").read_text() == build()


def test_claims_and_references_exist():
    with open(ROOT / "paper" / "claims.csv", newline="") as f:
        claims = list(csv.DictReader(f))
    for claim in claims:
        assert None not in claim and claim["limitation"]
        assert claim["experiment_id"] or claim["source"]
        for column in ("file", "figure"):
            assert not claim[column] or (ROOT / claim[column]).exists()
    known = set(re.findall(r"\{(REF-\d+)", (ROOT / "literature" / "references.bib").read_text()))
    texts = [ROOT / "paper" / "paper.md", ROOT / "paper" / "claims.csv", ROOT / "literature" / "review.md"]
    for path in texts:
        assert set(re.findall(r"REF-\d+", path.read_text())) <= known


def test_numbers_typed_by_hand():
    """Numbers in the text that no placeholder fills, recomputed from the saved runs."""
    text = " ".join((ROOT / "paper" / "paper.md").read_text().split())
    folder = ROOT / "results"
    second, third = (pd.read_csv(folder / v / "runs.csv.gz") for v in ("v2-main", "v3-main"))
    five = second[second["experiment_id"].eq("EXP-07-initial5")]
    low = five[five["arm"].eq("lattice-0.10") & five["outcome"].eq("border")]["external_share"]
    high = five[five["arm"].eq("lattice-0.50") & ~five["outcome"].eq("cascade")]["external_share"]
    assert (sum(low == 0), sum(low > 0), sum(high > 0)) == (43, 127, 67)
    assert "43 reached nobody outside and 127 reached someone" in text and "in 67 of them" in text
    mixed = second[second["experiment_id"].eq("EXP-12-initial3")].pivot(
        index="set_id", columns="arm", values="outcome").eq("cascade")
    ten, twenty = mixed["lattice-0.10"], mixed["lattice-0.20"]
    assert (sum(twenty & ~ten), sum(ten & ~twenty)) == (44, 47)
    assert "44 sets gained, 47 lost" in text
    steps = second[second["experiment_id"].eq("EXP-07-initial10")].groupby("arm")["steps_to_stop"].median()
    assert (steps["lattice-0.20"], steps["lattice-0.70"]) == (8, 5) and "from 8 to 5" in text
    for runs in (second, third):
        cascades = runs[runs["outcome"].eq("cascade")]
        assert (cascades["origin_share"] == 1).all() and f"{len(cascades):,}" in text
    assert (len(second), len(third)) == (200000, 186000)
    graphs = pd.read_csv(folder / "v2-main" / "graphs.csv.gz").set_index("graph_id")["mean_distance"]
    assert f"({graphs[graphs.index.str.endswith('matched-0.10-0.50')].mean():.2f} and 2.85)" in text


def test_local_links_resolve():
    for path in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"), *(ROOT / "paper").glob("*.md")]:
        for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", path.read_text()):
            assert (path.parent / link).exists(), (path.name, link)
