"""Scenario files, the runner and the command line."""

import copy
import json
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import social_matter.networks  # noqa: F401  (registers the grouped networks)
from graphdyn.runner import preflight, prepare, run_scenario, save
from graphdyn.scenario import ScenarioError, draw_values, load, parse
from social_matter.cli import main

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted((ROOT / "scenarios").glob("*.toml"))
BASE = tomllib.loads("""
name = "test"
runs = 4
seed = 5
[network]
kind = "grouped"
cross_share = 0.2
[rule]
kind = "competing"
threshold_a = 2
threshold_b = 2
[[start]]
state = "a"
count = 5
[[start]]
state = "b"
count = 3
step = 1
[[vary]]
key = "network.cross_share"
values = [0.1, 0.4]
""")


def changed(path, value):
    table = copy.deepcopy(BASE)
    *steps, last = path.split(".")
    place = table
    for step in steps:
        place = place[int(step)] if isinstance(place, list) else place[step]
    place[last] = value
    return table


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_shipped_scenarios_are_correct(path):
    assert load(path).points()


@pytest.mark.parametrize("path, value, message", [
    ("runs", "many", "scenario.runs"), ("runs", 0, "runs"), ("runs", True, "scenario.runs"),
    ("speed", 1, "unknown setting 'speed'"), ("folder", "/", "folder"),
    ("rule.kind", "magic", "unknown rule 'magic'"), ("rule.threshold_a", 0, "threshold_a"),
    ("rule.threshold_a", 1.5, "rule.threshold_a"), ("rule.tie", "x", "tie"),
    ("rule.threshold_a", {"mix": {"1": 0.5}}, "add up to 1"),
    ("rule.threshold_a", {"mix": {"x": 1}}, "must be a number"),
    ("rule.threshold_a", {"base": 2}, "use a number"),
    ("network.cross_share", 2, "must be between"), ("network.colour", 1, "colour"),
    ("start.0.place", "moon", "start.0.place"), ("start.0.state", "c", "start.0.state"),
    ("start.1.step", -1, "start.1"), ("start", [], "at least one"),
    ("vary.0.key", "rule.missing", "not set"), ("vary.0.values", [], "at least one value"),
    ("vary.0.values", [0.1, "x"], "network.cross_share"),
    ("report", {"state": "c"}, "report.state"), ("report", {"when": "later"}, "report.when"),
    ("report", {"among": "all"}, "report.among"), ("start.0.place", "anywhere", "report.among"),
    ("labels", {"c": "x"}, "labels"), ("loop", {"levels": [0, 1]}, "loop"),
])
def test_errors_name_the_setting(path, value, message):
    with pytest.raises(ScenarioError, match=message):
        table = changed(path, value)
        if path == "network.cross_share":
            table["vary"] = []
        parse(table)


def test_settings_share_networks_and_starters():
    table = changed("vary", [{"key": "start.1.step", "values": [0, 3]}])
    scenario = parse(table)
    first, second = (prepare(scenario, scenario.plan(p), run=2) for p in scenario.points())
    assert np.array_equal(first[0].source, second[0].source)
    assert [s.nodes for s in first[2]] == [s.nodes for s in second[2]]
    assert [s.step for s in second[2]] == [0, 3]
    assert not set(first[2][0].nodes) & set(first[2][1].nodes)
    assert (first[0].groups[first[2][0].nodes] == first[3]).all()


def test_values_per_node():
    rng = lambda: np.random.default_rng(1)  # noqa: E731
    mixed = draw_values({"mix": {"1": 0.05, "2": 0.9, "3": 0.05}}, 200, rng())
    assert np.bincount(mixed).tolist() == [0, 10, 180, 10]
    few, many = (draw_values({"base": 2, "share": s, "add": 1}, 200, rng()) for s in (0.1, 0.5))
    assert (few == 3).sum() == 20 and (many == 3).sum() == 100
    assert (many[few == 3] == 3).all()


def test_workers_do_not_change_results():
    scenario = parse(BASE)
    alone = run_scenario(scenario)
    together = run_scenario(scenario, 2, ("social_matter.networks",))
    for name, frame in alone.items():
        pd.testing.assert_frame_equal(frame, together[name])
    assert len(alone["runs"]) == 8


def test_command_line(tmp_path, capsys):
    (tmp_path / "edges.csv").write_text("source,target\na,b\nb,c\nc,d\n")
    (tmp_path / "groups.csv").write_text("node,group\na,x\nb,x\nc,y\nd,y\n")
    good = tmp_path / "good.toml"
    good.write_text("""
name = "chain"
runs = 2
seed = 1
report = { among = "others" }
[network]
kind = "edge-list"
path = "edges.csv"
groups = "groups.csv"
directed = true
[rule]
kind = "threshold"
threshold = 1
[[start]]
count = 1
place = "hubs"
""")
    assert main(["check", str(good)]) == 0
    assert main(["run", str(good), "--out", str(tmp_path / "out"), "--workers", "1"]) == 0
    assert set(p.name for p in (tmp_path / "out").iterdir()) == {
        "runs.csv", "summary.csv", "scenario.toml", "manifest.json"}
    capsys.readouterr()
    assert main(["trace", str(good)]) == 0
    trace = json.loads(capsys.readouterr().out)
    assert trace["stop"] == "stable" and trace["steps"][0] == {"inactive": 3, "active": 1}
    assert main(["list"]) == 0
    assert "grouped" in capsys.readouterr().out
    bad = tmp_path / "bad.toml"
    bad.write_text("name = ")
    assert main(["check", str(bad)]) == 2
    assert main(["run", str(tmp_path / "none.toml")]) == 2
    assert main(["trace", str(good), "--point", "9"]) == 2
    (tmp_path / "groups.csv").write_text("node,group\na,x\n")
    assert main(["run", str(good), "--workers", "1"]) == 2
    assert "without a group" in capsys.readouterr().err


# Defects found by the external review of 2026-12-22. Each test failed before its correction.

def path_scenario(tmp_path, **changes):
    """Seven nodes in a row, one starter, one contact needed."""
    (tmp_path / "e.csv").write_text("source,target\n" + "".join(f"{i},{i + 1}\n" for i in range(6)))
    return parse({"name": "path", "runs": 1, "seed": 1, "report": {"among": "others"},
                  "network": {"kind": "edge-list", "path": "e.csv"},
                  "rule": {"kind": "threshold", "threshold": 1}, "start": [{"count": 1}],
                  **changes}, tmp_path)


def test_runs_cut_by_the_limit_are_not_final(tmp_path):
    cut = run_scenario(path_scenario(tmp_path, max_steps=1))
    row = cut["summary"].iloc[0]
    assert cut["runs"]["cascade"].isna().all()
    assert (row["cascades"], row["unresolved"], row["cascade_low"], row["cascade_high"]) == (0, 1, 0, 1)
    assert pd.isna(row["cascade_share"]) and pd.isna(row["mean_share_active"])
    done = run_scenario(path_scenario(tmp_path, max_steps=10))["summary"].iloc[0]
    assert (done["cascades"], done["unresolved"], done["cascade_share"]) == (1, 0, 1)


def test_a_permanent_cascade_is_certain_before_the_end(tmp_path):
    report = {"among": "others", "cascade": 0.1}
    cut = run_scenario(path_scenario(tmp_path, max_steps=1, report=report))
    assert cut["runs"]["stop"].eq("limit").all() and cut["runs"]["cascade"].eq(True).all()
    rule = {"kind": "reversible", "on": 1, "off": 1}
    cut = run_scenario(path_scenario(tmp_path, max_steps=1, report=report, rule=rule))
    assert cut["runs"]["cascade"].isna().all()


def test_a_horizon_makes_the_limit_part_of_the_question(tmp_path):
    report = {"among": "others", "when": "horizon"}
    row = run_scenario(path_scenario(tmp_path, max_steps=1, report=report))["summary"].iloc[0]
    assert row["unresolved"] == 0 and row["cascade_share"] == 0


@pytest.mark.parametrize("changes, message", [
    ({"start": [{"count": 8}]}, "only 7 nodes available"),
    ({"start": [{"count": 7}]}, "no node is left"),
    ({"rule": {"kind": "reversible", "on": 1, "off": 0}, "loop": {"levels": [0, 1]}}, "never return"),
    ({"report": {"among": "outside"}}, "one group"),
])
def test_impossible_plans_fail_before_the_run(tmp_path, changes, message):
    with pytest.raises(ValueError, match=message):
        preflight(path_scenario(tmp_path, **changes))


def test_the_order_of_settings_does_not_matter(tmp_path):
    mix = {"mix": {"0.1": 0.5, "0.9": 0.5}}
    rules = [{"kind": "chance", "spread": mix, "stop": mix},
             {"kind": "chance", "stop": mix, "spread": mix}]
    first, second = (path_scenario(tmp_path, rule=rule) for rule in rules)
    for run in range(5):
        a, b = (prepare(s, s.plan({}), run)[1] for s in (first, second))
        assert a.spread.tolist() == b.spread.tolist() and a.stop.tolist() == b.stop.tolist()


def test_the_manifest_records_the_input_files(tmp_path):
    (tmp_path / "s.toml").write_text(
        'name = "p"\nruns = 1\nseed = 1\nreport = { among = "others" }\n[network]\nkind = "edge-list"\n'
        'path = "e.csv"\n[rule]\nkind = "threshold"\nthreshold = 1\n[[start]]\ncount = 1\n')
    sums = []
    for text in ("source,target\na,b\nb,c\n", "source,target\na,b\nb,d\n"):
        (tmp_path / "e.csv").write_text(text)
        save(tmp_path / "s.toml", tmp_path / "out")
        sums.append(json.loads((tmp_path / "out" / "manifest.json").read_text()))
    assert sums[0]["scenario_sha256"] == sums[1]["scenario_sha256"]
    assert sums[0]["input_sha256"] != sums[1]["input_sha256"]
    assert sums[0]["engine"]["version"]


def test_rewiring_inside_groups_leaves_the_rest_alone():
    plain, mixed = (parse({**BASE, "vary": [], "network": {**BASE["network"], "inner_tries": t}})
                    for t in (0, 5))
    a, b = (prepare(s, s.plan({}), 0)[0] for s in (plain, mixed))
    crossing = lambda net: {(int(x), int(y)) for x, y in zip(net.source, net.target)  # noqa: E731
                            if net.groups[x] != net.groups[y]}
    assert crossing(a) == crossing(b)
    assert (a.reach == b.reach).all()
    assert set(zip(a.source, a.target)) != set(zip(b.source, b.target))
