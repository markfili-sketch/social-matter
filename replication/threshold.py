"""Second calculation of the threshold process (SM11).

Written from PROJECT_PLAN.md, section 4.2, with the standard library only. It
must not import `social_matter`. It takes a list of edges and tracks, for each
node, how many distinct sources it has received, pushing messages outward from
the newest sharers instead of recounting neighborhoods.
"""


def replicate(nodes, edges, initial, k):
    """Return the list of sharer sets, one per time step, from time 0."""
    contacts = {v: set() for v in nodes}
    for a, b in edges:
        contacts[a].add(b)
        contacts[b].add(a)
    received = dict.fromkeys(contacts, 0)
    has_shared = set(initial)
    history = [set(has_shared)]
    frontier = set(has_shared)
    while frontier:
        touched = set()
        for source in frontier:
            for target in contacts[source]:
                received[target] += 1
                touched.add(target)
        frontier = {v for v in touched if v not in has_shared and received[v] >= k}
        if frontier:
            has_shared |= frontier
            history.append(set(has_shared))
    return history
