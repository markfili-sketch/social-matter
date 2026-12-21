import csv
import re
import sys
from pathlib import Path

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


def test_local_links_resolve():
    for path in [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"), *(ROOT / "paper").glob("*.md")]:
        for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", path.read_text()):
            assert (path.parent / link).exists(), (path.name, link)
