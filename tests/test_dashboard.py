import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from social_matter import simulate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "dashboard"))
import views  # noqa: E402

EXAMPLE = ROOT / "data" / "synthetic" / "valid"


def test_displayed_counts_match_the_example_file():
    steps = pd.read_csv(EXAMPLE / "steps.csv")
    for index in range(2):
        networks, _, initial, k = views.saved_pair(EXAMPLE, "EXP-03", f"example-lattice50-{index:04d}")
        shown = views.count_table({a: simulate(networks[a], initial, k) for a in networks})
        for arm, part in shown.groupby("arm"):
            saved = steps[steps["run_id"] == f"EXP-03-{index:04d}-{arm}"]
            assert part.drop(columns="arm").values.tolist() == saved.drop(columns="run_id").values.tolist()


def test_same_positions_and_distinct_symbols():
    networks, groups, initial, k = views.saved_pair(EXAMPLE, "EXP-03", "example-lattice50-0000")
    assert len(set(views.positions(groups).values())) == 200
    assert len({symbol for symbol, _, _ in views.STATES.values()}) == len(views.STATES)
    fig = views.comparison_figure(networks, groups, initial,
                                  {a: simulate(networks[a], initial, k) for a in networks})
    for frame in fig.frames:  # every node is drawn once in each network
        assert sum(len(t.x) for t in frame.data) == 400


def test_sources_are_named():
    run = simulate(views.EXAMPLE, "AB", 2)
    assert views.explain(views.EXAMPLE, run, 1) == ["C shares after hearing it from A and B."]


@pytest.mark.parametrize("source", ["Example file", "Free exploration"])
def test_app_runs(source):
    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=60).run()
    assert not app.exception
    app.selectbox(key="network_source").select(source).run()
    assert not app.exception
    if source == "Free exploration":
        assert any("not part of any reported result" in w.value for w in app.warning)


def test_app_shows_the_official_summary():
    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=60).run()
    row = pd.read_csv(ROOT / "results" / "main" / "summary.csv").iloc[0]
    shown = {m.label: m.value for m in app.metric}
    assert shown["Mean difference"] == f"{100 * row['mean_difference']:.1f} points"
