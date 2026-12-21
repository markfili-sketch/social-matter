"""The general engine: agreement of independent versions, and known properties."""

import json
import shutil
import subprocess
from pathlib import Path

import networkx as nx
import numpy as np
import pytest

import social_matter
from graphdyn import Chance, Competing, Network, Reversible, Seeding, Threshold, loop, simulate
from graphdyn.replay import FORMAT
from graphdyn.replay import replay as replay_file
from replication.dynamics import replay

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"threshold": Threshold, "reversible": Reversible, "chance": Chance, "competing": Competing}
MAX_STEPS = 40


class Tape:
    """Random generator that replays saved numbers, so all versions use the same ones."""

    def __init__(self, rows):
        self.rows = iter(rows)

    def random(self, n):
        return np.array(next(self.rows))


def random_case(seed, directed=False):
    rng = np.random.default_rng(seed)
    n = int(rng.integers(4, 30))
    graph = nx.gnp_random_graph(n, float(rng.uniform(0.05, 0.5)), seed=seed, directed=directed)
    per_node = lambda low, high: rng.integers(low, high, n).tolist()  # noqa: E731
    kind = ("threshold", "reversible", "chance", "competing")[seed % 4]
    if kind == "threshold":
        settings = {"threshold": per_node(1, 4)}
    elif kind == "reversible":
        on = per_node(1, 4)
        settings = {"on": on, "off": [k if seed % 3 else int(rng.integers(0, k + 1)) for k in on]}
    elif kind == "chance":
        settings = {"spread": rng.random(n).round(2).tolist(),
                    "stop": (rng.random(n) * (seed % 3 > 0)).round(2).tolist(),
                    "again": bool(rng.integers(2))}
    else:
        settings = {"threshold_a": per_node(1, 4), "threshold_b": per_node(1, 4),
                    "echo": float(rng.choice([0, 0.1, 0.25, 0.3, 0.5, 1])),
                    "tie": str(rng.choice(["a", "b", "more"])), "switch": per_node(0, 4)}
    seedings = [{"step": int(rng.integers(0, 4)) if i else 0,
                 "nodes": rng.choice(n, int(rng.integers(1, 4)), replace=False).tolist(),
                 "state": int(rng.integers(1, 3)) if kind == "competing" else 1,
                 "pinned": bool(rng.integers(2))} for i in range(3)]
    return {"n": n, "edges": [list(e) for e in graph.edges], "rule": {"kind": kind, **settings},
            "seedings": seedings, "draws": rng.random((MAX_STEPS, n)).tolist(),
            "max_steps": MAX_STEPS}


def run_case(case, directed=False):
    settings = {k: np.array(v) if isinstance(v, list) else v
                for k, v in case["rule"].items() if k != "kind"}
    network = Network.from_edges(case["n"], case["edges"], directed=directed)
    rule = KINDS[case["rule"]["kind"]](**settings)
    return rule, simulate(network, rule, [Seeding(**s) for s in case["seedings"]],
                          max_steps=MAX_STEPS, rng=Tape(case["draws"]))


@pytest.mark.parametrize("directed", [False, True])
def test_second_implementation_agrees_step_by_step(directed):
    stops = set()
    for seed in range(800):
        case = random_case(seed, directed)
        rule, run = run_case(case, directed)
        seedings = [(s["step"], s["nodes"], rule.states[s["state"]], s["pinned"])
                    for s in case["seedings"]]
        settings = {k: v for k, v in case["rule"].items() if k != "kind"}
        longer = min(MAX_STEPS, run.steps + 3)
        other = replay(case["n"], case["edges"], case["rule"]["kind"], settings, seedings, longer,
                       case["draws"], directed)
        named = [[rule.states[x] for x in row] for row in run.states]
        assert named == other[: run.steps + 1], seed
        if run.stop == "stable":  # the engine stopped early, the other version went on
            assert all(row == named[-1] for row in other[run.steps:]), seed
        elif run.stop == "cycle":
            assert named[-1] == named[-1 - run.period]
        stops.add((case["rule"]["kind"], run.stop))
    assert {("reversible", "cycle"), ("chance", "limit")} <= stops


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")
def test_browser_engine_agrees_step_by_step():
    cases = [random_case(seed) for seed in range(200)]
    out = subprocess.run(["node", str(ROOT / "simulator" / "check.js"), "rules"],
                         input=json.dumps(cases), capture_output=True, text=True, check=True)
    for case, got in zip(cases, json.loads(out.stdout), strict=True):
        _, run = run_case(case)
        assert got == {"frames": run.states.tolist(), "stop": run.stop, "period": run.period}


def test_threshold_rule_equals_the_engine_of_the_studies():
    for seed in range(40):
        graph = nx.random_regular_graph(6, 40, seed=seed)
        k = {i: 1 + (i * seed) % 3 for i in graph}
        old = social_matter.simulate(graph, range(5), k)
        names = list(graph)
        network = Network.from_networkx(graph)
        new = simulate(network, Threshold(np.array([k[i] for i in names])),
                       [Seeding([names.index(i) for i in range(5)])])
        assert new.stop == "stable"
        assert [{names[i] for i in np.flatnonzero(row)} for row in new.states] == \
            [set(step.shared) for step in old.steps]


def test_reversible_runs_end_still_or_alternate():
    """THM-005 of docs/engine.md: on undirected networks no cycle is longer than two."""
    periods = set()
    for seed in range(300):
        rng = np.random.default_rng(seed)
        network = Network.from_networkx(nx.gnp_random_graph(25, 0.2, seed=seed))
        on = rng.integers(1, 5, 25)
        run = simulate(network, Reversible(on, rng.integers(0, on + 1)),
                       [Seeding(rng.choice(25, 8, replace=False))])
        assert run.stop != "limit"
        periods.add(run.period)
    assert periods == {0, 2}


def test_directed_cycle_can_be_longer():
    ring = Network.from_edges(5, [(i, (i + 1) % 5) for i in range(5)], directed=True)
    run = simulate(ring, Reversible(1, 1), [Seeding([0])])
    assert (run.stop, run.period) == ("cycle", 5)
    assert run.share() == pytest.approx(0.2)


def test_certain_chance_equals_threshold_one():
    network = Network.from_networkx(nx.random_regular_graph(4, 60, seed=3))
    sure = simulate(network, Chance(1.0), [Seeding([0])], rng=np.random.default_rng(0))
    assert np.array_equal(sure.states, simulate(network, Threshold(1), [Seeding([0])]).states)


def test_chance_matches_the_exact_probability():
    """Three active contacts at 0.2 each: 1 - 0.8^3 = 0.488."""
    pairs = [(4 * g + i, 4 * g + 3) for g in range(20000) for i in range(3)]
    network = Network.from_edges(80000, pairs)
    starters = [4 * g + i for g in range(20000) for i in range(3)]
    run = simulate(network, Chance(0.2), [Seeding(starters)], max_steps=1,
                   rng=np.random.default_rng(1))
    assert run.share(1, np.arange(3, 80000, 4)) == pytest.approx(0.488, abs=0.015)


def test_names_of_nodes_do_not_matter():
    case = random_case(3)
    _, run = run_case(case)
    order = np.random.default_rng(0).permutation(case["n"])
    moved = {**case, "edges": [[int(order[a]), int(order[b])] for a, b in case["edges"]],
             "seedings": [{**s, "nodes": order[s["nodes"]].tolist()} for s in case["seedings"]],
             "rule": {k: np.array(v)[np.argsort(order)].tolist() if isinstance(v, list) else v
                      for k, v in case["rule"].items()}}
    assert np.array_equal(run_case(moved)[1].states[:, order], run.states)


def test_competing_items_are_symmetric():
    network = Network.from_networkx(nx.random_regular_graph(8, 100, seed=1))
    ab = simulate(network, Competing(2, 2), [Seeding(range(5), 1), Seeding(range(5, 10), 2)])
    ba = simulate(network, Competing(2, 2), [Seeding(range(5), 2), Seeding(range(5, 10), 1)])
    assert np.array_equal(np.array([0, 2, 1])[ab.states], ba.states)


def test_echo_turns_corrections_into_exposure():
    """Two contacts deny the claim. If the denial repeats it, the reader hears it twice."""
    network = Network.from_edges(3, [(0, 2), (1, 2)])
    start = [Seeding([0, 1], 2)]
    assert simulate(network, Competing(2, 3), start).states[-1, 2] == 0
    assert simulate(network, Competing(2, 3, echo=1.0), start).states[-1, 2] == 1


def test_loop_shows_memory_and_refuses_permanent_rules():
    network = Network.from_networkx(nx.complete_graph(6))
    rows = loop(network, Reversible(3, 3), range(6), [0, 2, 3, 6])
    share = {(r["direction"], r["level"]): r["share"] for r in rows}
    assert share["up", 0] == 0 and share["up", 2] == pytest.approx(2 / 6)
    assert share["down", 0] == share["up", 3] == 1
    for rule in (Threshold(2), Reversible(2, 0)):
        with pytest.raises(ValueError, match="return to rest"):
            loop(network, rule, range(6), [0, 1])


@pytest.mark.parametrize("call, message", [
    (lambda: Threshold(0), "threshold"), (lambda: Threshold(1.5), "threshold"),
    (lambda: Threshold(True), "threshold"), (lambda: Reversible(2, 3), "larger"),
    (lambda: Chance(1.2), "between"), (lambda: Chance(float("nan")), "between"),
    (lambda: Competing(1, 1, tie="x"), "tie"),
    (lambda: Network.from_edges(2, [(0, 0)]), "itself"),
    (lambda: Network.from_edges(2, [(0, 1), (1, 0)]), "twice"),
    (lambda: Network.from_edges(2, [(0, 2)]), "outside"),
    (lambda: Network.from_edges(0, []), "at least one"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Threshold(np.array([1])), []), "per node"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Chance(0.5), []), "pass rng"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Threshold(1), [Seeding([5])]), "outside"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Threshold(1), [Seeding([0], 7)]), "state"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Threshold(1), [Seeding([0.7])]), "whole"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Threshold(1), [Seeding([True, False])]), "whole"),
    (lambda: simulate(Network.from_edges(2, [(0, 1)]), Threshold(1), [Seeding([0], 1.5)]), "whole"),
])
def test_wrong_input_is_refused(call, message):
    with pytest.raises(ValueError, match=message):
        call()


def test_numpy_whole_numbers_are_accepted():
    network = Network.from_edges(2, [(0, 1)])
    assert simulate(network, Threshold(1), [Seeding(np.array([1], dtype=np.uint8))]).share() == 1


def test_state_at_a_step_after_the_end():
    pair = Network.from_edges(2, [(0, 1)])
    run = simulate(pair, Reversible(1, 1), [Seeding([0])])
    assert (run.stop, run.period) == ("cycle", 2)
    assert [run.at(t, nodes=[0]) for t in range(6)] == [1, 0, 1, 0, 1, 0]


def test_replay_of_a_saved_run():
    case = random_case(2)  # the chance rule
    rule, run = run_case(case)
    saved = {"format": FORMAT, "runs": [{
        "name": "A", "groups": [0] * case["n"], "edges": case["edges"], "rule": case["rule"],
        "seedings": case["seedings"], "max_steps": MAX_STEPS, "draws": case["draws"],
        "states": run.states.tolist(), "stop": run.stop, "period": run.period}]}
    assert replay_file(saved) == [("A", run.steps)]
    saved["runs"][0]["states"][-1][0] += 1
    with pytest.raises(ValueError, match="differ"):
        replay_file(saved)
    with pytest.raises(ValueError, match="not a saved run"):
        replay_file({"format": "other"})
