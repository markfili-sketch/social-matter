# Control experiments

Question: does the simulator follow the synchronous rule of plan section 4.2?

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

- These are software controls. They are not evidence about the main question,
  EXP-03, which has not been run.
- The two implementations use different algorithms but have the same author, so
  they could share a misreading of the specification. This is a self-review.
- "Exposed" counts every node with at least one active neighbor, including nodes
  that already share. An initial sharer with no active neighbor is not exposed.
