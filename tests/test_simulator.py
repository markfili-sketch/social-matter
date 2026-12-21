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



def test_page_scripts_run_without_missing_names():
    """Run the page scripts with a stand-in for the browser document."""
    stub = """
const fs = require("fs"), vm = require("vm"), path = require("path");
const dir = process.argv[1];
const any = () => new Proxy(function () {}, {
  get: (_, k) => k === Symbol.toPrimitive ? () => 0 : k === Symbol.iterator ? function* () {} :
    k === "length" ? 0 : k === "then" ? undefined : any(),
  set: () => true, apply: () => any(), construct: () => any(),
});
const context = vm.createContext({ document: any(), matchMedia: any(), getComputedStyle: any(),
  ResizeObserver: any(), MutationObserver: any(), navigator: any(), devicePixelRatio: 1,
  localStorage: any(), requestAnimationFrame: () => 0, setTimeout: () => 0, setInterval: () => 0,
  clearTimeout: () => 0, clearInterval: () => 0, performance, console });
context.window = context; context.self = context;
const html = fs.readFileSync(path.join(dir, "index.html"), "utf8");
for (const [, attributes, body] of html.matchAll(/<script([^>]*)>([\\s\\S]*?)<\\/script>/g)) {
  const src = attributes.match(/src="([^"]+)"/);
  vm.runInContext(src ? fs.readFileSync(path.join(dir, src[1]), "utf8") : body, context);
}
"""
    done = subprocess.run(["node", "-e", stub, str(ROOT / "simulator")],
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stderr[-1500:]


def test_loosening_keeps_every_edge_between_groups():
    code = """
const E = require(process.argv[1]), bad = [];
const crossing = (g) => g.edges.filter(([a, b]) => g.group(a) !== g.group(b)).map((e) => e.slice().sort((x, y) => x - y).join()).sort().join(" ");
for (let seed = 1; seed <= 20; seed++) for (const net of E.build({ groups: 4, size: 50, degree: 8 }, [0.05, 0.2, 0.6], seed)) {
  const copy = net.copy(); copy.loosen(1, E.random(seed));
  if (crossing(copy) !== crossing(net) || copy.near.some((s) => s.size !== 8)) bad.push(seed);
}
let refused = 0;
try { E.initial({ groups: 4, size: 20, initial: 20, correctors: 5, rule: "competing" }, 1); } catch { refused = 1; }
console.log(JSON.stringify([bad, refused]));
"""
    done = subprocess.run(["node", "-e", code, str(ROOT / "simulator" / "engine.js")],
                          capture_output=True, text=True, check=True)
    assert json.loads(done.stdout) == [[], 1]


def test_a_run_cut_by_the_limit_has_no_verdict():
    code = """
const E = require(process.argv[1]);
const net = new E.Network(8, 4, [[0,1],[1,2],[2,3],[3,4],[4,5],[5,6],[6,7]]);
const start = { nodes: [0], others: [], origin: 0 }, rule = { kind: "threshold", threshold: Array(8).fill(1) };
const kind = (max) => E.verdict(net, E.evolve(net, rule, [{ step: 0, nodes: [0], state: 1 }], null, max), rule, start, true).kind;
console.log(JSON.stringify([2, 5, 6, 20].map(kind)));
"""
    done = subprocess.run(["node", "-e", code, str(ROOT / "simulator" / "engine.js")],
                          capture_output=True, text=True, check=True)
    assert json.loads(done.stdout) == ["unresolved", "cascade", "cascade", "cascade"]
