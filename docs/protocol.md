# Main protocol (SM16)

Frozen by the commit that adds this file and `configs/main.toml`, tagged
`protocol-v1`. The main runs start after that commit. Any later change is
recorded in `docs/decisions.md` as a variant, and this file is kept.

This is an internal freeze, not a registration with an external service. The pilot
was seen before the protocol was written.

## Main comparison

- **Experiment.** EXP-03: 4 groups of 50 nodes, degree 8, k=2, five initial nodes
  in one group, the same nodes in both networks. Cross-group share 10% and 50%,
  tolerance 2 points.
- **Outcome.** Final external share, with denominator 150.
- **Estimate.** Mean over pairs of the share at 50% minus the share at 10%.
- **Hypothesis.** No direction is predicted. The pilot difference was close to zero.
- **Pairs.** 800 independent pairs, one initial selection each. The origin group
  rotates. Seeds from 100000 (networks) and 200000 (initial nodes).
- **Interval.** 95% bootstrap over pairs: 10,000 resamples, seed 424242, BCa;
  percentile if BCa is undefined. Identical differences are "degenerate".

## Reading the result

| Interval | Statement allowed |
|---|---|
| Excludes 0 | The two constructions differ in the observed direction, by the estimated amount |
| Includes 0, half-width at most 3 points | Any mean difference is small at the intended precision |
| Includes 0, half-width above 3 points | Inconclusive |

A mean near zero does not mean the networks behave alike in each pair. The table of
pairs that spread widely (at least 50%) on both, one or neither network is always
reported next to the mean.

## Secondary analyses

Descriptive, 800 pairs each, with no correction for multiple comparisons.

| ID | Change from EXP-03 |
|---|---|
| EXP-04 | 3 or 10 initial nodes; k=3 with 5 or 10 initial nodes; 400 nodes (groups of 100) |
| EXP-05 | Networks from the second procedure |
| EXP-06 | Five initial nodes spread over groups; outcome is the share among initially inactive nodes |

EXP-04 reports where the difference changes sign or disappears. Also reported:
runs that stop at once, and median steps to stop for pairs that spread widely on
both networks. EXP-01 (k=1) and EXP-02 (no initial nodes) run on 50 pairs as
software controls: the difference must be exactly 0.

## Exclusions and failures

No run is excluded because of its result. A pair is left out only when generation
fails under the rule of section 4.3, and it stays in `runs.csv` as failed. If a
control fails or the second implementation disagrees, results are withheld until
the cause is fixed, a test is added and all affected runs are repeated.

## Tolerances for reproduction

With the locked dependencies, every value except `commit` must be identical. The
percentile interval of the second implementation must lie within 0.5 points of the
main interval at both ends.
