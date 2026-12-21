"""EXP-00, EXP-01 and EXP-02 (PROJECT_PLAN.md, section 6)."""

import networkx as nx
import pytest

from replication.threshold import replicate
from social_matter import external_share, simulate

EDGES = [("A", "C"), ("B", "C"), ("C", "D")]
# Expected values are copied from the table in section 4.2, not computed.
EXP_00 = [(1, ["AB", "ABC", "ABCD"], 1.0), (2, ["AB", "ABC"], 0.75)]


@pytest.mark.parametrize("k, states, share", EXP_00)
def test_exp00_engine(k, states, share):
    run = simulate(nx.Graph(EDGES), "AB", k)
    assert [s.shared for s in run.steps] == [set(s) for s in states]
    assert run.final_share == share


@pytest.mark.parametrize("k, states, share", EXP_00)
def test_exp00_replication(k, states, share):
    history = replicate("ABCD", EDGES, "AB", k)
    assert history == [set(s) for s in states]
    assert len(history[-1]) / 4 == share


def test_exp00_d_is_exposed_but_does_not_share():
    run = simulate(nx.Graph(EDGES), "AB", 2)
    assert run.steps[0].exposed == {"C"}
    assert "D" in run.final.exposed - run.final.shared


CONNECTED = [
    nx.path_graph(30),
    nx.star_graph(20),
    nx.connected_watts_strogatz_graph(200, 8, 0.1, seed=1),
    nx.connected_watts_strogatz_graph(200, 8, 0.9, seed=2),
]


@pytest.mark.parametrize("graph", CONNECTED)
def test_exp01_threshold_one_reaches_everyone(graph):
    run = simulate(graph, [0], 1)
    assert run.final_share == 1.0
    # With k=1, a node shares exactly at its distance from the initial node.
    distance = nx.single_source_shortest_path_length(graph, 0)
    for step in run.steps:
        assert step.shared == {v for v, d in distance.items() if d <= step.index}


@pytest.mark.parametrize("k", [1, 2, 3])
@pytest.mark.parametrize("graph", CONNECTED)
def test_exp02_no_initial_nodes(graph, k):
    run = simulate(graph, [], k)
    assert len(run.steps) == 1
    assert not run.final.shared and not run.final.exposed
    assert replicate(graph, graph.edges, [], k) == [set()]


def test_external_share_uses_all_outside_nodes():
    run = simulate(nx.Graph(EDGES), "AB", 2)
    assert external_share(run, {"A": 0, "B": 0, "C": 1, "D": 1}, 0) == 0.5
    with pytest.raises(ValueError):
        external_share(run, {"A": 0, "B": 0, "C": 1}, 0)
    with pytest.raises(ValueError):
        external_share(run, dict.fromkeys("ABCD", 0), 0)


@pytest.mark.parametrize(
    "graph, initial, k",
    [
        (nx.DiGraph(EDGES), "A", 1),
        (nx.MultiGraph(EDGES), "A", 1),
        (nx.Graph(EDGES + [("A", "A")]), "A", 1),
        (nx.Graph([("A", "B"), ("C", "D")]), "A", 1),
        (nx.Graph(), "", 1),
        (nx.Graph(EDGES), "Z", 1),
        (nx.Graph(EDGES), "A", 0),
        (nx.Graph(EDGES), "A", 1.5),
    ],
)
def test_invalid_input_is_rejected(graph, initial, k):
    with pytest.raises(ValueError):
        simulate(graph, initial, k)


def test_second_hand_case():
    """Path 1-2-3-4-5 with initial nodes 1 and 3 (docs/model.md)."""
    path = [(1, 2), (2, 3), (3, 4), (4, 5)]
    expected = [{1, 3}, {1, 2, 3}]
    run = simulate(nx.Graph(path), [1, 3], 2)
    assert [s.shared for s in run.steps] == expected == replicate(range(1, 6), path, [1, 3], 2)
    assert run.final.exposed == {1, 2, 3, 4}
