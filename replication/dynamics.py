"""Second implementation of the rules in docs/engine.md, standard library only.

It imports nothing from `graphdyn` or `social_matter`. Nodes are visited one by one and
weights are exact fractions. The networks and random numbers are given from outside, so
a run can be compared step by step.
"""

from fractions import Fraction


def neighbours(n, edges, directed=False):
    acting = [[] for _ in range(n)]
    for a, b in edges:
        acting[b].append(a)
        if not directed:
            acting[a].append(b)
    return acting


def threshold(own, near, i, draw, s):
    return "active" if own == "active" or near.count("active") >= s["threshold"][i] else own


def reversible(own, near, i, draw, s):
    needed = s["off"][i] if own == "active" else s["on"][i]
    return "active" if near.count("active") >= needed else "inactive"


def chance(own, near, i, draw, s):
    if own == "inactive":
        missed = 1.0
        for _ in range(near.count("active")):
            missed *= 1 - s["spread"][i]
        return "active" if draw < 1 - missed else own
    if own == "active" and draw < s["stop"][i]:
        return "inactive" if s["again"] else "spent"
    return own


def competing(own, near, i, draw, s):
    b = Fraction(near.count("b"))
    a = near.count("a") + Fraction(str(s["echo"])) * b
    if own == "inactive":
        ready = {x for x, heard, need in (("a", a, s["threshold_a"][i]), ("b", b, s["threshold_b"][i]))
                 if heard >= need}
        if len(ready) == 2:
            if s["tie"] != "more":
                return s["tie"]
            return own if a == b else "a" if a > b else "b"
        return ready.pop() if ready else own
    mine, other, name = (a, b, "b") if own == "a" else (b, a, "a")
    return name if s["switch"][i] and other >= s["switch"][i] and other > mine else own


RULES = {"threshold": threshold, "reversible": reversible, "chance": chance, "competing": competing}


def replay(n, edges, rule, settings, seedings, steps, draws=None, directed=False):
    """Return the states at times 0..steps. seedings: (step, nodes, state, pinned)."""
    acting = neighbours(n, edges, directed)
    state, pinned, history = ["inactive"] * n, set(), []
    for t in range(steps + 1):
        if t:
            before = history[-1]
            state = [before[i] if i in pinned else
                     RULES[rule](before[i], [before[j] for j in acting[i]], i,
                                 draws[t - 1][i] if draws else None, settings)
                     for i in range(n)]
        for when, nodes, name, hold in seedings:
            if when == t:
                for i in nodes:
                    state[i] = name
                    (pinned.add if hold else pinned.discard)(i)
        history.append(state)
    return history
