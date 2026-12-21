"""Engine against the second implementation, step by step (SM11)."""

import subprocess
import sys
from itertools import combinations

import networkx as nx
import numpy as np

from replication.threshold import replicate
from social_matter import simulate


def compare(graph, initial, k):
    run = simulate(graph, initial, k)
    assert [s.shared for s in run.steps] == replicate(graph, graph.edges, initial, k)
    assert len(run.steps) - 1 <= run.n - len(run.steps[0].shared)


def test_every_connected_graph_on_four_nodes():
    pairs = list(combinations(range(4), 2))
    checked = 0
    for mask in range(2 ** len(pairs)):
        graph = nx.empty_graph(4)
        graph.add_edges_from(p for b, p in enumerate(pairs) if mask >> b & 1)
        if not nx.is_connected(graph):
            continue
        checked += 1
        for size in range(5):
            for initial in combinations(range(4), size):
                for k in (1, 2, 3):
                    compare(graph, initial, k)
    assert checked == 38  # number of connected labeled graphs on 4 nodes


def test_random_graphs():
    rng = np.random.default_rng(20261221)
    for seed in range(40):
        graph = nx.connected_watts_strogatz_graph(200, 8, 0.05 + 0.02 * seed, seed=seed)
        initial = rng.choice(200, size=5, replace=False).tolist()
        for k in (1, 2, 3):
            compare(graph, initial, k)


def test_replication_does_not_load_the_engine():
    code = (
        "import sys, replication.threshold;"
        "sys.exit(any(m.split('.')[0] in ('social_matter', 'networkx') for m in sys.modules))"
    )
    assert subprocess.run([sys.executable, "-c", code]).returncode == 0
