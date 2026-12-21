# Pilot report, version 2

150 sets, 15,000 runs, seeds from 300000 and 400000. Data in `results/v2-pilot`.
Edges are not committed: rerun `configs/v2-pilot.toml` to rebuild them.

![Sweep](../figures/v2-pilot/sweep.png)

![Failure modes](../figures/v2-pilot/failure-modes.png)

- With k=2, cascades are rare below 5% cross-group ties, most common around 20%,
  and less common again at 70% with 3 or 5 initial nodes.
- Failures at low shares happen at the border, and at high shares at the start.
- With k=3 and 10% cross-group ties, no tested number of initial nodes produced a
  cascade. Shares of 30% to 50% did.

**Trials before this pilot.** A first draft on the same seeds also tried k=3 with 25,
30, 40 and 50 initial nodes at two shares, and thresholds of 10% one, 80% two and 10%
three with five initial nodes. That mix produced a cascade in every run, so the pilot
uses 5%, 90% and 5%.

**Anomalies.** None. No failed set, and no discrepancy in the second implementation.
