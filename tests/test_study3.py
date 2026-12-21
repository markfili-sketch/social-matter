"""Study 3: treatments, timing, and agreement of three engines on the same edges."""

import copy
import json
import shutil
import subprocess
import tomllib
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import pytest

from graphdyn import Network
from social_matter import design, simulate
from social_matter.study3 import base_networks, follow, neighbours, run_study, shape

ROOT = Path(__file__).resolve().parents[1]
MAIN = tomllib.loads((ROOT / "configs" / "v3-main.toml").read_text())


@pytest.fixture(scope="module")
def small():
    config = copy.deepcopy(MAIN)
    config["design"]["sets"] = 3
    edges = {}
    return config, run_study(config, "test", 1, lambda rows: edges.update(rows)), edges


def links(text):
    return [tuple(map(int, e.split("-"))) for e in text.split()]


def test_base_networks_are_those_of_study_two():
    made, groups, _ = base_networks(500003, MAIN["family"]["lattice"], [0.1, 0.2, 0.5], 0.005)
    old, _, _ = design.make_arms(500003, [f"lattice-{s}" for s in (0.1, 0.2, 0.5)], 4, 50, 8, 0.005)
    for share, edges in made.items():
        assert {tuple(sorted(e)) for e in edges} == {
            tuple(sorted(e)) for e in old[f"lattice-{share}"].edges}


def test_treated_networks_keep_every_bridge(small):
    config, frames, edges = small
    graphs = frames["graphs"].set_index("graph_id")
    for name, row in graphs.iterrows():
        sizes = config["family"][row["family"]]["sizes"]
        group = np.repeat(range(len(sizes)), sizes)
        base = f"{name.rsplit(row['treatment'], 1)[0]}base"
        cross = lambda text: {e for e in links(text) if group[e[0]] != group[e[1]]}  # noqa: E731
        assert cross(edges[name]) == cross(edges[base])
        if row["treatment"].startswith("replaced"):
            goal = float(row["treatment"].split("-")[1])
            assert goal <= row["replaced"] <= goal + 2 / row["inner_edges"]


def test_shape_against_networkx(small):
    _, frames, edges = small
    for name, row in frames["graphs"].set_index("graph_id").iloc[::17].iterrows():
        graph = nx.Graph(links(edges[name]))
        assert row["triangles"] == sum(nx.triangles(graph).values()) // 3
        assert row["mean_distance"] == pytest.approx(nx.average_shortest_path_length(graph))
    ring = neighbours(6, [(i, (i + 1) % 6) for i in range(6)])
    assert shape(ring, [0] * 6) == {"triangles": 0, "inner_triangles": 0, "mean_distance": 1.8}


def test_times_on_a_path():
    """Groups 0-1 and 2-3 in a row, one contact needed: one new node at each step."""
    path = Network.from_edges(4, [(0, 1), (1, 2), (2, 3)], groups=[0, 0, 1, 1])
    out = follow(path, [0], 1, 0)
    assert (out["first_wave"], out["step_filled"], out["step_outside"], out["step_cascade"],
            out["steps_to_stop"]) == (1, 1, 2, 2, 3)
    stuck = follow(path, [0], 2, 0)
    assert (stuck["first_wave"], stuck["step_filled"], stuck["step_outside"], stuck["outcome"]) == (
        0, None, None, "ignition")


def test_starters_are_nested_and_shared(small):
    _, frames, _ = small
    nodes = frames["initial"].set_index(["experiment_id", "set_id"])["nodes"].str.split().map(set)
    for i in range(3):
        assert nodes["EXP-13", i] < nodes["EXP-15-initial5", i] < nodes["EXP-15-initial10", i] < nodes[
            "EXP-16", i]


def test_three_engines_agree_on_the_same_edges(small):
    _, frames, edges = small
    initial = frames["initial"].set_index(["experiment_id", "set_id"])["nodes"]
    runs = frames["runs"]
    runs = runs[runs["family"].eq("lattice")]
    cases, expected = [], []
    for r in runs.itertuples():
        start = [int(v) for v in initial[r.experiment_id, r.set_id].split()]
        graph = nx.empty_graph(200)
        graph.add_edges_from(links(edges[r.graph_id]))
        old = simulate(graph, start, r.k)
        outside = sum(v // 50 != r.origin_group for v in old.final.shared) / 150
        assert (outside, old.final.index) == (pytest.approx(r.external_share), r.steps_to_stop)
        cases.append({"n": 200, "size": 50, "edges": links(edges[r.graph_id]), "initial": start,
                      "k": [r.k] * 200, "origin": r.origin_group})
        expected.append((r.external_share, r.steps_to_stop, r.outcome))
    assert len(cases) >= 100
    if shutil.which("node"):
        done = subprocess.run(["node", str(ROOT / "simulator" / "check.js"), "runs"],
                              input=json.dumps(cases), capture_output=True, text=True, check=True)
        got = [(x["external"], x["steps"], x["kind"]) for x in json.loads(done.stdout)]
        assert [g[1:] for g in got] == [e[1:] for e in expected]
        assert np.allclose([g[0] for g in got], [e[0] for e in expected])


def test_sets_do_not_depend_on_each_other(small):
    config, frames, _ = small
    again = run_study(config, "test", 2)
    pd.testing.assert_frame_equal(frames["runs"], again["runs"])
    pd.testing.assert_frame_equal(frames["graphs"], again["graphs"])
