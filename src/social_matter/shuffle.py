"""Change who is tied to whom inside groups, and nothing else.

A swap replaces two edges (a,b), (c,d) of the same group with (a,c), (b,d). Every node
keeps its number of neighbors, and every edge between groups stays exactly as it is.
"""

from dataclasses import dataclass

import numpy as np

BATCH = 4096


@dataclass(frozen=True)
class Shuffled:
    edges: list
    tries: int
    accepted: int
    inner: int  # edges inside groups
    replaced: float  # share of the original inner edges that are gone


def shuffle_inner(edges, groups, rng: np.random.Generator, *, tries: int | None = None,
                  replaced: float | None = None, max_tries: int = 0) -> Shuffled | None:
    """Swap inner edges, with a fixed number of tries or until a share is replaced.

    Both ends of a try are drawn from all edges, so most tries fail when few edges are
    inner. With `replaced`, stops at the first swap that reaches the share, and returns
    None if `max_tries` is not enough.
    """
    if (tries is None) == (replaced is None):
        raise ValueError("give either tries or replaced")
    edges = [tuple(e) for e in edges]
    original = {e for e in edges if groups[e[0]] == groups[e[1]]}
    present, gone, accepted, count = set(edges), 0, 0, 0
    inner, m = len(original), len(edges)
    limit = tries if tries is not None else max_tries
    goal = None if replaced is None else replaced * inner
    while count < limit and (goal is None or gone < goal):
        picks = rng.integers(m, size=(BATCH, 2)).tolist()
        flips = rng.integers(2, size=BATCH).tolist()
        for (i, j), flip in zip(picks, flips):
            if count >= limit or (goal is not None and gone >= goal):
                break
            count += 1
            (a, b), (c, d) = edges[i], edges[j]
            if not groups[a] == groups[b] == groups[c] == groups[d]:
                continue
            if flip:
                c, d = d, c
            if len({a, b, c, d}) < 4:
                continue
            e, f = (a, c) if a < c else (c, a), (b, d) if b < d else (d, b)
            if e in present or f in present:
                continue
            old = (edges[i], edges[j])
            present.difference_update(old)
            present.update((e, f))
            gone += sum(x in original for x in old) - (e in original) - (f in original)
            edges[i], edges[j] = e, f
            accepted += 1
    if goal is not None and gone < goal:
        return None
    return Shuffled(edges, count, accepted, inner, gone / inner if inner else 0.0)
