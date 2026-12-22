# Control experiments

Question: does the simulator follow the synchronous rule of [model.md](model.md)?

Reproduce with `make install && make test`. Dependency versions are pinned in
`requirements.lock`; Python 3.12 or 3.13.

| ID | Input | Expected | Observed |
|---|---|---|---|
| EXP-00 | Four nodes, edges AC, BC, CD, initial A and B | 100% for k=1, 75% for k=2, with the listed intermediate states | As expected, in both implementations |
| EXP-01 | k=1, connected graphs, one initial node | Everyone shares, each node at its graph distance | As expected on 4 graphs |
| EXP-02 | No initial nodes, k = 1, 2, 3 | No exposure and no sharing | As expected on 4 graphs |

Cross-check: `replication/threshold.py` matches the engine at every step on all
38 connected labeled graphs with four nodes (every initial set, k = 1, 2, 3) and
on 40 random 200-node graphs.

## Limits

- These are software controls. They are not evidence about the main question.
- The two implementations use different algorithms but have the same author, so
  they could share a misreading of the specification. This is a self-review.
- "Exposed" counts every node with at least one active neighbor, including nodes
  that already share. An initial sharer with no active neighbor is not exposed.

# Main results (SM19)

`make reproduce` runs all 13,000 runs again, recomputes them with the second
implementation and compares every file with `results/main`.

| Date | Environment | Result |
|---|---|---|
| 2026-12-21 | Fresh clone and virtual environment, Python 3.13, locked dependencies | All six files identical, 0 discrepancies |
| Every relevant push | GitHub Actions, Python 3.12 (`reproduce.yml`) | See the workflow history |

Main BCa interval 0.54 to 5.72 points; percentile interval of the second
implementation 0.57 to 5.69. Both ends agree within the 0.5-point tolerance.

The version 2 runs used commit `284d0ea`. All 200,000 were recomputed by the second
implementation without discrepancies, including the 17 tests and their adjustment.
`make v2-check` repeats the first 200 sets and compares every row.

The main runs of version 1 used commit `8acdaeb`, after the protocol commit `737264f`.

The version 3 runs used commit `79fca6c`, which froze the protocol. All 186,000 were
recomputed by the second implementation without discrepancies, with degrees, connection and
cross-group ties of every network and all tests. `make v3-check` repeats the first 100 sets. `make v3`
repeats all and compares the checksum of the edges, which are not stored (197 MB).

Files of studies 2 and 3 match only with the locked dependencies.
