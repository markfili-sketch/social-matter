import networkx as nx
import pytest

from social_matter import graphs
from social_matter.graphs import GenerationError, cross_share, make_pair, measures, ring_groups


@pytest.mark.parametrize("generator", ["lattice", "random"])
@pytest.mark.parametrize("seed", range(5))
def test_pairs_match_the_specification(generator, seed):
    pair = make_pair(seed, 0.1, 0.5, generator=generator)
    for graph, target in ((pair.low, 0.1), (pair.high, 0.5)):
        assert graph.number_of_nodes() == 200 and graph.number_of_edges() == 800
        assert {d for _, d in graph.degree} == {8}
        assert nx.is_connected(graph) and nx.number_of_selfloops(graph) == 0
        assert abs(cross_share(graph.edges, pair.groups) - target) <= 0.02


def test_same_seed_gives_the_same_pair():
    a, b, c = make_pair(3, 0.1, 0.5), make_pair(3, 0.1, 0.5), make_pair(4, 0.1, 0.5)
    assert set(a.high.edges) == set(b.high.edges) != set(c.high.edges)


def test_ring_start_and_measures():
    graph = nx.Graph(ring_groups(1, 10, 4))
    m = measures(graph, dict.fromkeys(graph, 0))
    assert m["triangles"] == 10 and m["min_degree"] == m["max_degree"] == 4
    assert m["cross_edge_share"] == 0


def test_stopping_rule(monkeypatch):
    with pytest.raises(GenerationError):  # two groups of 10 cannot reach 99%
        make_pair(0, 0.1, 0.99, n_groups=2, size=10, degree=8)
