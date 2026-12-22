"""Study 4. Skipped when external/requirements.txt is not installed."""

import networkx as nx
import numpy as np
import pytest

from external.adoption import Exposure, curvature, two_sided
from external.simulated import joined_villages
from replication.threshold import replicate


def test_outside_programs_agree_on_uneven_networks():
    pytest.importorskip("cynetdiff")
    pytest.importorskip("ndlib")
    from external.outside import cynetdiff_run, ndlib_run

    rng = np.random.default_rng(4)
    for seed in range(15):
        graph = nx.gnm_random_graph(40, 90, seed=seed)  # some nodes have few or no contacts
        needed = rng.integers(1, 4, 40).tolist()
        initial = rng.choice(40, 4, replace=False).tolist()
        history = replicate(range(40), graph.edges, initial, dict(enumerate(needed)))
        assert cynetdiff_run(40, graph.edges, initial, needed) == history[-1]
        assert ndlib_run(40, graph.edges, initial, needed) == (history[-1], len(history) - 1)


def village(seed, n=20):
    ties = nx.gnm_random_graph(n, 60, seed=seed).edges
    return {"names": sorted(ties), "toa": [None] * n}


def test_joining_villages_keeps_every_degree():
    all_villages = {v: village(v) for v in range(5)}
    made = list(joined_villages(all_villages, np.random.default_rng(1)))
    degrees = [sorted(d for _, d in nx.Graph(edges).degree) for _, _, edges in made]
    assert all(d == degrees[0] for d in degrees)
    for share, groups, edges in made:
        assert len(set(edges)) == 240
        across = sum(groups[a] != groups[b] for a, b in edges)
        assert share <= across / 240 < share + 2 / 240


def test_odds_ratio_by_hand():
    # Six people name 0 and 1. Three saw both adopt, and here everyone names the same people,
    # so exposure is equal inside a year and no comparison is possible.
    names = [(i, j) for i in range(2, 8) for j in (0, 1)]
    records = Exposure({1: {"names": names, "toa": [1, 1, 2, 2, None, None, None, None]}})
    assert records.odds_ratio(records.toa, (1, 1), (2, np.inf)) == np.inf
    # Person 1 never adopts for half of them: 2 of 3 exposed twice adopt, 1 of 3 exposed once.
    names = [(i, 0) for i in range(3, 9)] + [(i, 1) for i in (3, 4, 5)] + [(i, 2) for i in (6, 7, 8)]
    toa = [1, 1, None, 2, 2, None, 2, None, None]
    records = Exposure({1: {"names": names, "toa": toa}})
    records.block[:] = 0
    assert records.odds_ratio(records.toa, (1, 1), (2, np.inf)) == pytest.approx(4)


def test_small_statistics():
    x = np.arange(10.0)
    assert curvature(x, -(x - 4.5) ** 2)[2] < 0
    assert two_sided(5, [0] * 99) == pytest.approx(0.02)
    assert two_sided(0, [0] * 99) == 1
