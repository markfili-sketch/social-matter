"""Run the threshold rule in two programs written by other people.

NDlib (BSD-2-Clause) and CyNetDiff (MIT) know fractional thresholds only, so "at least k
contacts" becomes "at least k/degree" in NDlib. In CyNetDiff every contact weighs 1/1024
and a person needs k/1024. Both fractions are exact in the arithmetic of the programs.
"""

import array
import logging

UNIT = 1024


def cynetdiff_run(n, edges, initial, needed):
    """Return the final sharers. `needed` lists the threshold of each node."""
    from cynetdiff.models import LinearThresholdModel

    contacts = [[] for _ in range(n)]
    for a, b in edges:
        contacts[a].append(b)
        contacts[b].append(a)
    starts, flat = array.array("I"), array.array("I")
    for near in contacts:
        starts.append(len(flat))
        flat.extend(sorted(near))
    weights = array.array("f", [1 / UNIT]) * len(flat)
    model = LinearThresholdModel(starts, flat, influence=weights)
    model.set_seeds([int(i) for i in initial])
    model._assign_thresholds(array.array("f", [k / UNIT for k in needed]))
    model.advance_until_completion()
    return set(model.get_activated_nodes())


def ndlib_run(n, edges, initial, needed):
    """Return (final sharers, steps until nobody is added)."""
    import ndlib.models.epidemics as epidemics
    import ndlib.models.ModelConfig as configs
    import networkx as nx

    logging.disable(logging.CRITICAL)
    graph = nx.Graph()
    graph.add_nodes_from(range(n))
    graph.add_edges_from(edges)
    model = epidemics.ThresholdModel(graph)
    config = configs.Configuration()
    config.add_model_initial_configuration("Infected", [int(i) for i in initial])
    for i in range(n):
        # A person with fewer contacts than k can never reach the threshold.
        config.add_node_configuration("threshold", i, needed[i] / graph.degree(i) if graph.degree(i) else 2.0)
    model.set_initial_status(config)
    model.iteration()
    steps = 0
    while model.iteration()["status"]:
        steps += 1
    return {i for i, state in model.status.items() if state == 1}, steps
