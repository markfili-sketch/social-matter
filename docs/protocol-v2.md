# Protocol version 2

Frozen by the commit that adds this file and `configs/v2-main.toml`. The main runs
start after that commit. Version 1 ([protocol.md](protocol.md)) and its results
stay unchanged. This is an internal freeze, written after the version 1 results and
the version 2 pilot were seen. It is not an external registration.

## Why a second version

| Weakness of version 1 | Change |
|---|---|
| Only 10% and 50% cross-group ties | Sweep of nine shares from 2% to 70% |
| Edge swaps also change triangles | Extra arm with the same cross-group edges as the 10% network and the triangle count of the 50% network |
| Mean of outcomes that sit near 0 or 1 | Binary outcome, exact paired tests |
| No correction for multiple comparisons | Holm adjustment over all 17 confirmatory tests |
| Failure modes found after the fact | Classes fixed here and tested on new seeds |
| 400 nodes with the same five initial nodes | Also ten initial nodes, the same fraction as in 200 nodes |
| k=3 with almost no spreading | k=3 with 10, 15 and 20 initial nodes over the whole sweep |
| Equal thresholds for all | Mixed thresholds with the same mean |

## Outcome

Each run ends in one class:

- **cascade**: at least 50% of the nodes outside the origin group shared;
- **border**: no cascade, and at least 90% of the origin group shared;
- **ignition**: no cascade, and less than 90% of the origin group shared.

## Design

2,000 sets. A set has one network seed (from 500000), one choice of initial nodes in
one group (seeds from 600000) and rotates the origin group. All arms of a set use
the same initial nodes and, where used, the same thresholds. Networks have degree 8.
Share tolerance: 0.5 points.

| ID | Content |
|---|---|
| EXP-07 | k=2, sweep, 3, 5 or 10 initial nodes |
| EXP-08 | k=2, triangle control, 3 or 5 initial nodes |
| EXP-09 | k=2, sweep, the whole origin group starts: isolates the passage between groups |
| EXP-10 | k=2, 400 nodes, 5 or 10 initial nodes |
| EXP-11 | k=3, sweep, 10, 15 or 20 initial nodes |
| EXP-12 | 5% of nodes with k=1, 90% with k=2, 5% with k=3; sweep; 1, 3 or 5 initial nodes |

**Reading the triangle control.** For each set, (50% minus 10%) equals the
clustering step (triangle-matched 10% minus 10%) plus the share step (50% minus
triangle-matched 10%). The first step changes no cross-group edge. The second keeps
the triangle count within 5%. Mean distance is still not matched, and the split
depends on taking the steps in this order.

## Confirmatory tests

All two-sided, at 5% after Holm adjustment over the 17 tests. Contrasts use the exact
McNemar test on sets. Contrasts were chosen from the pilot.

| ID | Experiment | Comparison | Question |
|---|---|---|---|
| R1 | EXP-07, 5 initial | 10% and 50% | Version 1 comparison, new seeds |
| S1, S2 | EXP-07, 5 initial | 5% and 20%; 20% and 70% | Is an intermediate share best? |
| S3, S4 | EXP-07, 3 initial | 5% and 20%; 20% and 70% | Same |
| C1, C2 | EXP-08, 3 initial | Clustering step; share step | Which step drives the difference? |
| C3, C4 | EXP-08, 5 initial | Clustering step; share step | Same |
| N1, N2 | EXP-10, 5 and 10 initial | 10% and 50% | Does size matter once initial nodes scale? |
| K1, K2 | EXP-11, 15 initial | 10% and 30%; 30% and 70% | Is an intermediate share best with k=3? |
| H1, H2 | EXP-12, 3 initial | 5% and 20%; 20% and 70% | Same, with mixed thresholds |
| F1 | EXP-07, 5 initial, 10% | border against ignition | Do failures at 10% happen at the border? |
| F2 | EXP-07, 5 initial, 50% | border against ignition | Do failures at 50% happen at the start? |

"An intermediate share is best" is stated for a setting only if both of its tests
are significant and point to the middle value. F1 and F2 are exact tests against one
half. Everything else is descriptive.

**Intervals.** Agresti-Min 95% intervals for paired differences and Wilson intervals
for single proportions. They are not adjusted for multiplicity.

**Sample size.** Version 1 suggests that about 14% of sets are discordant in R1, with
a difference near 3 points. With 2,000 sets that gives a z value near 3.7.

## Failures and reproduction

No run is excluded because of its result. A set whose networks cannot be built stays
as failed. The second implementation must match every run, or results are withheld.
Repeating the first 200 sets must give identical rows, because each set depends only
on its own seeds.
