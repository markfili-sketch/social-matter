"""The browser engine (simulator/engine.js) against the Python engine."""

import json
import shutil
import subprocess
from pathlib import Path

import networkx as nx
import pytest

from social_matter import design, simulate

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")


def node(*args, data=None):
    out = subprocess.run(["node", str(ROOT / "simulator" / "check.js"), *args],
                         input=data and json.dumps(data), capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_same_networks_give_the_same_runs():
    cases, expected = [], []
    for seed in range(12):
        graphs, groups, _ = design.make_arms(
            seed, ["lattice-0.05", "matched-0.10-0.50", "lattice-0.10", "lattice-0.50"], 4, 50, 8, 0.005)
        for count, k in ((3, 2), (15, 3), (5, None)):
            origin = seed % 4
            initial = design.initial_nodes(groups, count, "origin", origin, seed)
            mixed = design.thresholds(groups, {"1": 0.05, "2": 0.9, "3": 0.05}, seed)
            limits = mixed if k is None else dict.fromkeys(groups, k)
            for graph in graphs.values():
                run = simulate(graph, initial, limits)
                inside = sum(groups[i] == origin for i in run.final.shared)
                external = (len(run.final.shared) - inside) / 150
                expected.append((design.classify(external, inside / 50), run.final.index, external,
                                 sum(nx.triangles(graph).values()) // 3))
                cases.append({"n": 200, "size": 50, "edges": [list(e) for e in graph.edges],
                              "initial": initial, "k": [limits[i] for i in range(200)], "origin": origin})
    for got, (kind, steps, external, triangles) in zip(node("runs", data=cases), expected, strict=True):
        assert got["connected"]
        assert (got["kind"], got["steps"], got["triangles"]) == (kind, steps, triangles)
        assert got["external"] == pytest.approx(external)


def test_own_networks_give_similar_cascade_rates():
    """Independent generator: rates must be near the version 2 main results."""
    import pandas as pd
    summary = pd.read_csv(ROOT / "results" / "v2-main" / "summary.csv")
    sets = 600
    for count, rates in node("rates", str(sets)).items():
        saved = summary[summary["experiment_id"].eq(f"EXP-07-initial{count}")]["cascade_share"]
        for a, b in zip(rates, saved, strict=True):
            spread = (max(b * (1 - b), 0.01) * (1 / sets + 1 / 2000)) ** 0.5
            assert abs(a - b) < 4 * spread

