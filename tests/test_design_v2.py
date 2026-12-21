import tomllib
from pathlib import Path

import networkx as nx
import pytest

from replication.recompute_v2 import check_tests, coin_p, recompute
from replication.threshold import replicate
from social_matter import design, simulate
from social_matter.paired import binomial_two_sided, holm, mcnemar, wilson

ROOT = Path(__file__).resolve().parents[1]


def small_config(sets=3):
    config = tomllib.loads((ROOT / "configs" / "v2-main.toml").read_text())
    config["design"]["sets"] = sets
    return config


def test_matched_arm_keeps_cross_edges_and_matches_triangles():
    names = ["lattice-0.10", "matched-0.10-0.50", "lattice-0.50"]
    for seed in range(4):
        graphs, groups, _ = design.make_arms(seed, names, 4, 50, 8, 0.005)
        low, matched, high = (graphs[a] for a in names)

        def cross(g):
            return {tuple(sorted(e)) for e in g.edges if groups[e[0]] != groups[e[1]]}

        def triangles(g):
            return sum(nx.triangles(g).values()) // 3

        assert cross(low) == cross(matched)
        assert {d for g in graphs.values() for _, d in g.degree} == {8}
        assert 0.95 * triangles(high) <= triangles(matched) <= triangles(high) < triangles(low) / 3


def test_mixed_thresholds_agree_between_implementations():
    graph = nx.connected_watts_strogatz_graph(200, 8, 0.2, seed=1)
    k = design.thresholds({i: 0 for i in range(200)}, {"1": 0.05, "2": 0.9, "3": 0.05}, 7)
    assert sorted(set(k.values())) == [1, 2, 3] and list(k.values()).count(2) == 180
    run = simulate(graph, range(5), k)
    assert [s.shared for s in run.steps] == replicate(graph, graph.edges, range(5), k)
    with pytest.raises(ValueError):
        simulate(graph, [0], {0: 1})


def test_outcome_classes():
    assert design.classify(0.5, 1.0) == "cascade"
    assert design.classify(0.49, 0.9) == "border"
    assert design.classify(0.0, 0.89) == "ignition"


def test_paired_statistics():
    # 1 against 8 discordant sets: 2 * (1 + 9) / 2**9
    first = [1] * 11 + [0] * 9
    second = [1] * 10 + [0] + [1] * 8 + [0]
    out = mcnemar(first, second)
    assert (out["only_first"], out["only_second"]) == (1, 8)
    assert out["p_value"] == pytest.approx(20 / 512) == pytest.approx(coin_p(1, 8))
    assert out["difference"] == pytest.approx(0.35) and out["ci_low"] < 0.35 < out["ci_high"]
    assert mcnemar([1, 0], [1, 0])["p_value"] == 1.0
    assert all(binomial_two_sided(a, 30) == pytest.approx(coin_p(a, 30 - a)) for a in range(31))
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert wilson(0, 10)[0] == pytest.approx(0) and wilson(0, 10)[1] == pytest.approx(0.2775, abs=1e-4)


def test_design_runs_and_is_recomputed(tmp_path, monkeypatch):
    config = small_config()
    frames = design.run_design(config, "test")
    design.check(frames["runs"], config)
    text = (ROOT / "configs" / "v2-main.toml").read_text().replace("sets = 2000", "sets = 3")
    (tmp_path / "small.toml").write_text(text)
    monkeypatch.setattr("sys.argv", ["design", str(tmp_path / "small.toml"), str(tmp_path / "out"),
                                     "--workers", "1"])
    design.main()
    checked, results, errors, _ = recompute(tmp_path / "out")
    assert errors == [] and checked == len(frames["runs"])

    import sys
    sys.path.insert(0, str(ROOT / "analysis"))
    from analyze_v2 import confirm
    tests = confirm(frames["runs"], config["confirmatory"])
    tests.to_csv(tmp_path / "out" / "tests.csv", index=False)
    assert check_tests(tmp_path / "out", results, config["confirmatory"]) == []


def test_missing_runs_are_reported():
    config = small_config(1)
    runs = design.run_design(config, "test")["runs"]
    with pytest.raises(ValueError, match="wrong number of runs"):
        design.check(runs.iloc[1:], config)
