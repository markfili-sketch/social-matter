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


def test_numbers_of_the_outside_checks():
    """Section 10 is typed by hand, so its numbers are compared with the saved results."""
    text = " ".join((ROOT / "paper" / "paper.md").read_text().split())
    results = ROOT / "results"
    runs = pd.read_csv(results / "v4-main" / "simulated_summary.csv").set_index(["experiment_id", "share"])
    share = lambda exp, s: f"{100 * runs.loc[(exp, s), 'cascade_share']:.0f}%"  # noqa: E731
    a = [share("EXP-19", s) for s in (0.02, 0.10, 0.70)]
    assert f"in {a[0]} of runs at 2% cross-group ties, {a[1]} at 10% and {a[2]} at 70%" in text
    for place in ("korea", "brazil"):
        b = [share(f"EXP-20-{place}", s) for s in (0.05, 0.20, 0.70)]
        assert f"from {b[0]} to {b[1]} to {b[2]} with" in text
    tests = pd.read_csv(results / "v4-main" / "tests.csv").set_index(["experiment_id", "contrast"])
    assert tests["supported"].tolist() == [True] * 6 + [False] * 6
    odds = [tests.loc[(f"EXP-21-{p}", "two or more against one")] for p in ("korea", "brazil")]
    assert (f"were {odds[0]['estimate']:.2f} in Korea (adjusted p = {odds[0]['p_holm']:.2f}) "
            f"and {odds[1]['estimate']:.2f} in Brazil") in text
    bend = [tests.loc[(f"EXP-22-{p}", "curvature of adoption over share"), "p_value"] for p in ("korea", "brazil")]
    assert f"(p = {bend[0]:.2f} and {bend[1]:.2f})" in text
    assert pd.read_csv(results / "v4-main" / "villages.csv")["share"].min() > 0.21
    laws = pd.read_csv(results / "v6-main" / "tests.csv").set_index(["test", "contrast"])
    assert f"(odds {laws.loc[('whole map', 'two or more against one'), 'odds_ratio']:.2f})" in text
    step = laws.loc[("second step against first", "ratio of the odds ratios")]
    assert f"(ratio {step['odds_ratio']:.2f}, 95% interval {step['low']:.2f} to {step['high']:.2f})" in text
