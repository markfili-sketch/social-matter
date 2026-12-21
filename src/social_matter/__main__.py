"""Print the four-node example of PROJECT_PLAN.md, section 4.2."""

import networkx as nx

from .engine import simulate


def main() -> None:
    graph = nx.Graph([("A", "C"), ("B", "C"), ("C", "D")])
    for k in (1, 2):
        run = simulate(graph, "AB", k)
        print(f"k={k}")
        for s in run.steps:
            print(f"  step {s.index}: shared={','.join(sorted(s.shared))}"
                  f" exposed={','.join(sorted(s.exposed))}")
        print(f"  final share: {run.final_share:.0%}")


if __name__ == "__main__":
    main()
