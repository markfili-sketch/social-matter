# Pilot report (SM15)

Data: `results/pilot`, 100 pairs per experiment, 1,600 runs. Seeds from 10000
(networks) and 20000 (initial nodes). These runs are never part of the main
analysis. Reproduce with `make pilot`.

![Outcomes](../figures/pilot/outcomes.png)

| Experiment | Mean at 10% | Mean at 50% | Difference (points) | 95% interval | SD |
|---|---|---|---|---|---|
| EXP-03 | 91.1% | 91.1% | -0.1 | -8.0 to 7.8 | 39.8 |
| EXP-04, 3 initial | 64.1% | 48.1% | -16.0 | -24.9 to -7.1 | 46.3 |
| EXP-04, 10 initial | 91.1% | 100.0% | 8.9 | 4.0 to 15.8 | 28.4 |
| EXP-04, k=3 | 0.0% | 0.0% | 0.0 | 0.0 to 0.0 | 0.1 |
| EXP-04, k=3, 10 initial | 0.2% | 0.4% | 0.2 | 0.1 to 0.4 | 0.9 |
| EXP-04, 400 nodes | 82.0% | 58.1% | -23.9 | -33.9 to -15.0 | 47.3 |
| EXP-05 | 95.0% | 88.1% | -6.9 | -14.9 to 1.0 | 40.4 |
| EXP-06 | 60.0% | 89.0% | 29.0 | 18.1 to 40.0 | 55.5 |

**Variability.** Outcomes sit near 0 or 1, so differences are mostly -100, 0 or
+100 points. For a half-width of 3 points in EXP-03,
$n=(1.96\times 39.8/3)^2\approx 677$. We use **800** pairs.

**Degenerate cases.** With k=3 almost nothing spreads on either network. Both are
kept as the threshold variant that marks where the comparison loses meaning. In
EXP-03, 4% of the runs at 50% stopped at once, and none at 10%.

**Saturation.** In EXP-03, 83% of pairs spread widely on both networks. The main
outcome therefore mostly measures how often a cascade fails to start. This is a
known limit of the configuration, not a reason to change the main comparison.

**Network structure.** Going from 10% to 50% cross-group ties lowers mean triangles
from 874 to 182 and mean distance from 3.76 to 2.85.

**Generation.** No restart and no failed pair. In 200 separate trials the swaps
reached 50% in under 700 attempts, against a limit of 80,000.

**Cost.** About 12 seconds on 4 cores.

**Anomalies.** None. The second implementation recomputed all 1,600 runs without
discrepancies.
