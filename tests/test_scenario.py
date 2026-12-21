"""Scenario files, the runner and the command line."""

import copy
import json
import tomllib
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import social_matter.networks  # noqa: F401  (registers the grouped networks)
from graphdyn.runner import prepare, run_scenario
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
