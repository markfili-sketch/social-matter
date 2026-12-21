import tomllib
from pathlib import Path

import pytest

from replication.recompute import recompute
from social_matter import experiment
from social_matter.graphs import GenerationError
from social_matter.records import ValidationError, load, problems

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configs" / "example.toml"
EXAMPLE = ROOT / "data" / "synthetic" / "valid"


@pytest.fixture(scope="module")
def frames():
    return experiment.run_config(tomllib.loads(CONFIG.read_text()), "test")


def test_valid_example_is_accepted_and_reproducible(frames):
    runs, steps = load(EXAMPLE)
    columns = [c for c in runs if c != "commit"]
    assert runs[columns].to_csv() == frames["runs"][columns].to_csv()
    assert steps.to_csv() == frames["steps"].to_csv()


def test_invalid_example_is_rejected():
    with pytest.raises(ValidationError, match="final_external_share: out of range"):
        load(ROOT / "data" / "synthetic" / "invalid")


def test_result_does_not_depend_on_workers(frames):
    parallel = experiment.run_config(tomllib.loads(CONFIG.read_text()), "test", workers=2)
    assert all(parallel[name].equals(frames[name]) for name in frames)


def test_recompute_agrees_and_detects_tampering(tmp_path):
    checked, differences, errors = recompute(EXAMPLE)
    assert (checked, len(differences), errors) == (4, 2, [])
    for f in EXAMPLE.iterdir():
        (tmp_path / f.name).write_bytes(f.read_bytes())
    text = (tmp_path / "initial.csv").read_text().splitlines()
    text[1] = text[1].rsplit(" ", 1)[0]  # drop one initial node
    (tmp_path / "initial.csv").write_text("\n".join(text) + "\n")
    assert recompute(tmp_path)[2]


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda r, s: (r.iloc[:-1], s[s.run_id != r.run_id.iloc[-1]]), "incomplete pair"),
        (lambda r, s: (r.assign(run_id=r.run_id.iloc[0]), s), "duplicate run_id"),
        (lambda r, s: (r, s.assign(exposed_count=999)), "a count exceeds n"),
        (lambda r, s: (r, s.assign(new_shared_count=1)), "running sum"),
        (lambda r, s: (r.assign(final_share=0.5), s), "final_share"),
        (lambda r, s: (r, s[s.run_id != r.run_id.iloc[0]]), "runs without steps"),
        (lambda r, s: (r.assign(final_share=None), s), "missing value"),
        (lambda r, s: (r.drop(columns="note"), s), "columns must be"),
    ],
)
def test_inconsistent_records_are_reported(frames, change, message):
    runs, steps = change(frames["runs"].copy(), frames["steps"].copy())
    assert any(message in p for p in problems(runs, steps))


def test_failed_generation_is_kept(monkeypatch):
    def fail(*args):
        raise GenerationError("no valid pair")

    monkeypatch.setattr(experiment, "make_pair", fail)
    out = experiment.run_config(tomllib.loads(CONFIG.read_text()), "test")
    assert (out["runs"]["status"] == "failed").all() and len(out["runs"]) == 4
    assert problems(out["runs"], out["steps"]) == []


def test_spread_initial_nodes():
    groups = {i: i // 50 for i in range(200)}
    nodes = experiment.initial_nodes(groups, 5, "spread", None, 1)
    assert len(set(nodes)) == 5
    assert sorted(sum(groups[i] == g for i in nodes) for g in range(4)) == [1, 1, 1, 2]
