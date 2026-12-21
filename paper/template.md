# Community Structure and Narrative Sharing in Synthetic Social Networks: A Paired Threshold Simulation

**Author.** Markiyan Filipchuk

**Status.** Draft of an open teaching replication. Self-reviewed only, not
submitted, no license chosen. Reference codes refer to
[references.bib](../literature/references.bib).

## Abstract

We ask how far a synthetic message travels when the ties of a network concentrate
inside groups. A node shares after k distinct neighbors have shared. In a first
study, 800 matched pairs of 200-node networks showed a small mean difference between
10% and 50% cross-group ties, {{EXP-03.mean_difference|pp}} points (95% interval
{{EXP-03.ci_low|pp}} to {{EXP-03.ci_high|pp}}), whose sign changed across variants. A second
study, with a new frozen protocol, new seeds and 2,000 matched sets, points to a reason. The
chance of a global cascade rises and then falls as cross-group ties increase. With k=2
and three initial nodes it is {{v2:EXP-07-initial3:lattice-0.05:cascade_share|pct0}} at 5%,
{{v2:EXP-07-initial3:lattice-0.20:cascade_share|pct0}} at 20% and
{{v2:EXP-07-initial3:lattice-0.70:cascade_share|pct0}} at 70%. The same pattern holds with
k=3 and with mixed thresholds, at different shares. With few cross-group ties, cascades
stop at the border of the starting group. With many, they fail to start. When triangles
are held fixed, the loss from more cross-group ties remains with three initial nodes.
This agrees with earlier work and we claim no novelty. The results describe artificial
rules on artificial networks. They say nothing about beliefs or real platforms.

## 1. Introduction

A message that needs one source to be repeated benefits from any shortcut. A
message that needs confirmation from several sources depends on overlapping ties,
which shortcuts tend to remove [REF-003, REF-004]. Community structure therefore has
two opposed effects: it helps reinforcement inside a group and limits passage
between groups [REF-005, REF-007].

We rebuild this known tension in a small setting that a beginner can check by hand.
**We claim no novelty.** The contribution is a matched design, two protocols frozen
before their main runs, a second implementation of the calculation, and a simulator
that anyone can use in a browser.

## 2. Earlier work

Watts [REF-001] studied thresholds on the fraction of active neighbors in random
networks. Centola and Macy [REF-003] rewired lattices while preserving degrees and
found that contagions needing several sources can fail when ties are randomized.
Centola [REF-002] observed wider spread of a health behavior in clustered online
networks. Galstyan and Cohen [REF-005] used an absolute threshold with initial nodes
in one of two communities, and Nematzadeh and co-authors [REF-007] found that an
intermediate community strength lets a cascade spread with the fewest initial nodes.
Wan and co-authors [REF-010] compared ring lattices with degree-preserving rewired
networks under probabilistic reinforcement, and found that random networks spread as
far or farther in most of the settings they studied. The optimum persists
with many communities, and the same authors describe both sides of it: groups that are
too insulated, and groups with too few internal ties to start [REF-011]. Triangles can
raise or lower cascade size in random networks, depending on the mean degree [REF-012].
Our rule is bootstrap percolation [REF-008]. The [comparison table](../literature/review.md) lists the
limits of our search.

## 3. Model

On a simple connected graph with node set $V$ and neighborhoods $N(i)$,

$$A(t+1)=A(t)\cup\{\,i\in V : |N(i)\cap A(t)|\ge k\,\}.$$

Updates are simultaneous and sharing is permanent. The process stops after at most
$|V|-|A(0)|$ steps with new sharers. Proofs and hand cases are in the
[specification](../docs/model.md).

Each network has four groups of 50 nodes, and every node has eight neighbors.
Groups start as ring lattices. Swaps that preserve degrees turn within-group edges
into cross-group edges until 10% of edges cross groups; the same procedure continues
to 50% for the second network of the pair.

| Mean over 800 networks | 10% cross-group ties | 50% cross-group ties |
|---|---|---|
| Triangles | {{lattice50-low.triangles|int}} | {{lattice50-high.triangles|int}} |
| Mean distance | {{lattice50-low.distance}} | {{lattice50-high.distance}} |

The two networks differ in several properties at once. We attribute differences to
the pair of constructions, not to the cross-group share alone.

## 4. Study 1: methods

The outcome is the share of the 150 nodes outside the origin group that have shared
at the end. Both networks of a pair use the same five initial nodes, all in one
group. A separate pilot of 100 pairs set the number of pairs at 800, for a half-width
of about 3 points. The [protocol](../docs/protocol.md) fixed the configuration,
seeds, analysis and reading of the interval before the main runs. It was written
after seeing the pilot, and it is an internal freeze, not an external registration.

We resample pairs 10,000 times and report a 95% BCa interval. Secondary experiments
are descriptive, without correction for multiple comparisons. No run was excluded
and no network failed to generate.

## 5. Study 1: results

**Controls.** With k=1 every node shared in all 100 runs, and with no initial node
nobody shared or was exposed.

**Main comparison.** The mean external share was {{EXP-03.mean_low|pct}} at 10% and
{{EXP-03.mean_high|pct}} at 50%, a difference of {{EXP-03.mean_difference|pp}} points
(95% interval {{EXP-03.ci_low|pp}} to {{EXP-03.ci_high|pp}}). By the frozen rule, the two
constructions differ in favor of the network with more cross-group ties. The
effect is small and the lower end of the interval is close to zero.

The mean hides an all-or-nothing outcome. The message reached at least half of the
external nodes on both networks in {{EXP-03.large_both|pct0}} of pairs, only at 10% in
{{EXP-03.large_only_low|pct0}}, only at 50% in {{EXP-03.large_only_high|pct0}}, and on neither
in {{EXP-03.large_neither|pct0}}. When it spread on both, the median number of steps was
{{EXP-03.median_steps_low_if_large_both|int}} at 10% and
{{EXP-03.median_steps_high_if_large_both|int}} at 50%.

![Distribution of outcomes](../figures/main/outcomes.png)

*Figure 1. Final external share in EXP-03. Runs end near 0% or near 100%.*

**Sensitivity.** Differences are in percentage points. The last column gives the
percentage of pairs with wide spread on both networks, only at 10%, only at 50%, and
on neither.

| Experiment | Mean at 10% | Mean at 50% | Difference | 95% interval | Both / only 10% / only 50% / neither |
|---|---|---|---|---|---|
| EXP-03 (main) | {{EXP-03.mean_low|pct}} | {{EXP-03.mean_high|pct}} | {{EXP-03.mean_difference|pp}} | {{EXP-03.ci_low|pp}} to {{EXP-03.ci_high|pp}} | {{EXP-03.large_both|pct0}} / {{EXP-03.large_only_low|pct0}} / {{EXP-03.large_only_high|pct0}} / {{EXP-03.large_neither|pct0}} |
| EXP-04, 3 initial | {{EXP-04-initial3.mean_low|pct}} | {{EXP-04-initial3.mean_high|pct}} | {{EXP-04-initial3.mean_difference|pp}} | {{EXP-04-initial3.ci_low|pp}} to {{EXP-04-initial3.ci_high|pp}} | {{EXP-04-initial3.large_both|pct0}} / {{EXP-04-initial3.large_only_low|pct0}} / {{EXP-04-initial3.large_only_high|pct0}} / {{EXP-04-initial3.large_neither|pct0}} |
| EXP-04, 10 initial | {{EXP-04-initial10.mean_low|pct}} | {{EXP-04-initial10.mean_high|pct}} | {{EXP-04-initial10.mean_difference|pp}} | {{EXP-04-initial10.ci_low|pp}} to {{EXP-04-initial10.ci_high|pp}} | {{EXP-04-initial10.large_both|pct0}} / {{EXP-04-initial10.large_only_low|pct0}} / {{EXP-04-initial10.large_only_high|pct0}} / {{EXP-04-initial10.large_neither|pct0}} |
| EXP-04, k=3 | {{EXP-04-k3.mean_low|pct}} | {{EXP-04-k3.mean_high|pct}} | {{EXP-04-k3.mean_difference|pp}} | {{EXP-04-k3.ci_low|pp}} to {{EXP-04-k3.ci_high|pp}} | {{EXP-04-k3.large_both|pct0}} / {{EXP-04-k3.large_only_low|pct0}} / {{EXP-04-k3.large_only_high|pct0}} / {{EXP-04-k3.large_neither|pct0}} |
| EXP-04, k=3, 10 initial | {{EXP-04-k3-initial10.mean_low|pct}} | {{EXP-04-k3-initial10.mean_high|pct}} | {{EXP-04-k3-initial10.mean_difference|pp}} | {{EXP-04-k3-initial10.ci_low|pp}} to {{EXP-04-k3-initial10.ci_high|pp}} | {{EXP-04-k3-initial10.large_both|pct0}} / {{EXP-04-k3-initial10.large_only_low|pct0}} / {{EXP-04-k3-initial10.large_only_high|pct0}} / {{EXP-04-k3-initial10.large_neither|pct0}} |
| EXP-04, 400 nodes | {{EXP-04-n400.mean_low|pct}} | {{EXP-04-n400.mean_high|pct}} | {{EXP-04-n400.mean_difference|pp}} | {{EXP-04-n400.ci_low|pp}} to {{EXP-04-n400.ci_high|pp}} | {{EXP-04-n400.large_both|pct0}} / {{EXP-04-n400.large_only_low|pct0}} / {{EXP-04-n400.large_only_high|pct0}} / {{EXP-04-n400.large_neither|pct0}} |
| EXP-05, second generator | {{EXP-05.mean_low|pct}} | {{EXP-05.mean_high|pct}} | {{EXP-05.mean_difference|pp}} | {{EXP-05.ci_low|pp}} to {{EXP-05.ci_high|pp}} | {{EXP-05.large_both|pct0}} / {{EXP-05.large_only_low|pct0}} / {{EXP-05.large_only_high|pct0}} / {{EXP-05.large_neither|pct0}} |
| EXP-06, spread initial nodes | {{EXP-06.mean_low|pct}} | {{EXP-06.mean_high|pct}} | {{EXP-06.mean_difference|pp}} | {{EXP-06.ci_low|pp}} to {{EXP-06.ci_high|pp}} | {{EXP-06.large_both|pct0}} / {{EXP-06.large_only_low|pct0}} / {{EXP-06.large_only_high|pct0}} / {{EXP-06.large_neither|pct0}} |

EXP-06 has no origin group, so its denominator is the initially inactive nodes.

![Paired differences](../figures/main/differences.png)

*Figure 2. Mean paired differences with 95% bootstrap intervals.*

The sign changes with the number of initial nodes, with network size and with the
procedure that builds the networks. With k=3 almost nothing spreads on either
network, so the comparison carries little information there.

**How runs stay small (exploratory, added after seeing the results).** A run is small
when it reached under half of the external nodes. The origin group is "filled" when
at least 90% of it shared.

| Experiment | Small runs at 10% | of which origin filled | Small runs at 50% | of which origin filled |
|---|---|---|---|---|
| EXP-03 (main) | {{EXP-03.small_low|int}} | {{EXP-03.filled_low|int}} | {{EXP-03.small_high|int}} | {{EXP-03.filled_high|int}} |
| EXP-04, 3 initial | {{EXP-04-initial3.small_low|int}} | {{EXP-04-initial3.filled_low|int}} | {{EXP-04-initial3.small_high|int}} | {{EXP-04-initial3.filled_high|int}} |
| EXP-04, 400 nodes | {{EXP-04-n400.small_low|int}} | {{EXP-04-n400.filled_low|int}} | {{EXP-04-n400.small_high|int}} | {{EXP-04-n400.filled_high|int}} |
| EXP-05, second generator | {{EXP-05.small_low|int}} | {{EXP-05.filled_low|int}} | {{EXP-05.small_high|int}} | {{EXP-05.filled_high|int}} |

In EXP-03, almost all small runs at 10% filled the origin group and then failed to
leave it. No small run at 50% filled the origin group: the message stopped earlier.
This suggests two opposed ways to fail, one at the border between groups and one at
the start. It is consistent with the change of sign: with three initial nodes, small
runs became more common on both networks, and most of all at 50%. Study 2 tests this
explanation on new seeds.

## 6. Study 2: methods

Study 1 left open which cross-group share is best, whether triangles explain the
difference, and how to summarize outcomes that are nearly all or nothing. The
[second protocol](../docs/protocol-v2.md) was frozen after a new pilot of 150 sets. It
was informed by study 1 and by that pilot.

A set has one network seed, one choice of initial nodes in one group, and networks at
nine cross-group shares from 2% to 70%, all with eight neighbors per node. There are
2,000 sets and 200,000 runs. Each run is classed as a **cascade** (at least half of the
external nodes shared), **border** (no cascade, at least 90% of the origin group shared)
or **ignition** (no cascade, less than 90% of the origin group shared).

**Triangle control.** Starting from the 10% network, we rewired only within-group edges
until the triangle count matched the 50% network of the same set (means
{{matched.triangles|int}} and {{matched.goal|int}}). Cross-group edges did not change. The
10% to 50% difference then splits into a clustering step and a share step. Mean distance
is not matched (3.16 and 2.85), and the split depends on the order of the steps.

**Tests.** 17 preset tests: 15 paired contrasts with the exact McNemar test, and two
exact tests on failure classes. P-values are adjusted together with the Holm method.
Differences have Agresti-Min 95% intervals, not adjusted for multiplicity.

## 7. Study 2: results

No set failed to generate.

![Cascade share by cross-group ties](../figures/v2-main/sweep.png)

*Figure 3. Share of runs with a global cascade. Bands are 95% Wilson intervals.*

| Runs with a cascade, by cross-group share | 2% | 5% | 10% | 20% | 30% | 40% | 50% | 60% | 70% |
|---|---|---|---|---|---|---|---|---|---|
| k=2, 3 initial | {{v2:EXP-07-initial3:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-07-initial3:lattice-0.70:cascade_share|pct0}} |
| k=2, 5 initial | {{v2:EXP-07-initial5:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-07-initial5:lattice-0.70:cascade_share|pct0}} |
| k=2, 10 initial | {{v2:EXP-07-initial10:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-07-initial10:lattice-0.70:cascade_share|pct0}} |
| k=2, whole origin group | {{v2:EXP-09:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-09:lattice-0.70:cascade_share|pct0}} |
| k=3, 10 initial | {{v2:EXP-11-initial10:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-11-initial10:lattice-0.70:cascade_share|pct0}} |
| k=3, 15 initial | {{v2:EXP-11-initial15:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-11-initial15:lattice-0.70:cascade_share|pct0}} |
| k=3, 20 initial | {{v2:EXP-11-initial20:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-11-initial20:lattice-0.70:cascade_share|pct0}} |
| mixed, 1 initial | {{v2:EXP-12-initial1:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-12-initial1:lattice-0.70:cascade_share|pct0}} |
| mixed, 3 initial | {{v2:EXP-12-initial3:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-12-initial3:lattice-0.70:cascade_share|pct0}} |
| mixed, 5 initial | {{v2:EXP-12-initial5:lattice-0.02:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.05:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.10:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.20:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.30:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.40:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.50:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.60:cascade_share|pct0}} | {{v2:EXP-12-initial5:lattice-0.70:cascade_share|pct0}} |

**An intermediate share is best** in all four settings tested: k=2 with three and with
five initial nodes, k=3 with fifteen, and mixed thresholds with three. The best share is
not a constant. It is near 20% for k=2 and between 20% and 40% for k=3. With ten initial
nodes and k=2 there is no decline up to 70%.

| Test | Comparison | Change in cascades (points) | 95% interval | Sets gained / lost | Adjusted p |
|---|---|---|---|---|---|
| R1 | k=2, 5 initial: 10% to 50% (version 1 comparison) | {{v2:R1:difference|pp}} | {{v2:R1:ci_low|pp}} to {{v2:R1:ci_high|pp}} | {{v2:R1:only_second|int}} / {{v2:R1:only_first|int}} | {{v2:R1:p_holm|p}} |
| S1 | k=2, 5 initial: 5% to 20% | {{v2:S1:difference|pp}} | {{v2:S1:ci_low|pp}} to {{v2:S1:ci_high|pp}} | {{v2:S1:only_second|int}} / {{v2:S1:only_first|int}} | {{v2:S1:p_holm|p}} |
| S2 | k=2, 5 initial: 20% to 70% | {{v2:S2:difference|pp}} | {{v2:S2:ci_low|pp}} to {{v2:S2:ci_high|pp}} | {{v2:S2:only_second|int}} / {{v2:S2:only_first|int}} | {{v2:S2:p_holm|p}} |
| S3 | k=2, 3 initial: 5% to 20% | {{v2:S3:difference|pp}} | {{v2:S3:ci_low|pp}} to {{v2:S3:ci_high|pp}} | {{v2:S3:only_second|int}} / {{v2:S3:only_first|int}} | {{v2:S3:p_holm|p}} |
| S4 | k=2, 3 initial: 20% to 70% | {{v2:S4:difference|pp}} | {{v2:S4:ci_low|pp}} to {{v2:S4:ci_high|pp}} | {{v2:S4:only_second|int}} / {{v2:S4:only_first|int}} | {{v2:S4:p_holm|p}} |
| C1 | 3 initial: fewer triangles, same cross-group edges | {{v2:C1:difference|pp}} | {{v2:C1:ci_low|pp}} to {{v2:C1:ci_high|pp}} | {{v2:C1:only_second|int}} / {{v2:C1:only_first|int}} | {{v2:C1:p_holm|p}} |
| C2 | 3 initial: 10% to 50%, same triangles | {{v2:C2:difference|pp}} | {{v2:C2:ci_low|pp}} to {{v2:C2:ci_high|pp}} | {{v2:C2:only_second|int}} / {{v2:C2:only_first|int}} | {{v2:C2:p_holm|p}} |
| C3 | 5 initial: fewer triangles, same cross-group edges | {{v2:C3:difference|pp}} | {{v2:C3:ci_low|pp}} to {{v2:C3:ci_high|pp}} | {{v2:C3:only_second|int}} / {{v2:C3:only_first|int}} | {{v2:C3:p_holm|p}} |
| C4 | 5 initial: 10% to 50%, same triangles | {{v2:C4:difference|pp}} | {{v2:C4:ci_low|pp}} to {{v2:C4:ci_high|pp}} | {{v2:C4:only_second|int}} / {{v2:C4:only_first|int}} | {{v2:C4:p_holm|p}} |
| N1 | 400 nodes, 5 initial: 10% to 50% | {{v2:N1:difference|pp}} | {{v2:N1:ci_low|pp}} to {{v2:N1:ci_high|pp}} | {{v2:N1:only_second|int}} / {{v2:N1:only_first|int}} | {{v2:N1:p_holm|p}} |
| N2 | 400 nodes, 10 initial: 10% to 50% | {{v2:N2:difference|pp}} | {{v2:N2:ci_low|pp}} to {{v2:N2:ci_high|pp}} | {{v2:N2:only_second|int}} / {{v2:N2:only_first|int}} | {{v2:N2:p_holm|p}} |
| K1 | k=3, 15 initial: 10% to 30% | {{v2:K1:difference|pp}} | {{v2:K1:ci_low|pp}} to {{v2:K1:ci_high|pp}} | {{v2:K1:only_second|int}} / {{v2:K1:only_first|int}} | {{v2:K1:p_holm|p}} |
| K2 | k=3, 15 initial: 30% to 70% | {{v2:K2:difference|pp}} | {{v2:K2:ci_low|pp}} to {{v2:K2:ci_high|pp}} | {{v2:K2:only_second|int}} / {{v2:K2:only_first|int}} | {{v2:K2:p_holm|p}} |
| H1 | mixed k, 3 initial: 5% to 20% | {{v2:H1:difference|pp}} | {{v2:H1:ci_low|pp}} to {{v2:H1:ci_high|pp}} | {{v2:H1:only_second|int}} / {{v2:H1:only_first|int}} | {{v2:H1:p_holm|p}} |
| H2 | mixed k, 3 initial: 20% to 70% | {{v2:H2:difference|pp}} | {{v2:H2:ci_low|pp}} to {{v2:H2:ci_high|pp}} | {{v2:H2:only_second|int}} / {{v2:H2:only_first|int}} | {{v2:H2:p_holm|p}} |

**The first comparison again.** On new seeds, 50% cross-group ties again gave slightly
more cascades than 10% with five initial nodes (R1). The two shares lie on opposite
sides of the peak, so their difference is a poor summary of the effect of structure.

**Two ways to fail.** At 10%, {{v2:F1:only_second|int}} of {{v2:F1:sets|int}} runs without a
cascade stopped at the border. At 50%, none of {{v2:F2:sets|int}} did: all failed to fill
the origin group. Both tests have adjusted p < 0.0001. When the whole origin group starts
(EXP-09), ignition cannot fail. Cascades then occur as often as with five or ten initial
nodes up to 10%, and always from 20%. So the left side of the curve is set by the passage
between groups, and the right side by the start.

![Failure classes](../figures/v2-main/failure-modes.png)

*Figure 4. How runs end, by cross-group share.*

**Triangles.** With three initial nodes, fewer triangles with the same cross-group edges
*increased* cascades (C1), and raising the share at a fixed triangle count reduced them
(C2). Loss of triangles therefore does not explain the fall. With five initial nodes the
clustering step was small and the share step was not distinguishable from zero (C3, C4).
That mean hides both failure classes: {{v2:EXP-08-initial5:matched-0.10-0.50:border|int}}
border failures before the step, {{v2:EXP-08-initial5:lattice-0.50:ignition|int}} ignition
failures after it.

**Size.** With 400 nodes and five initial nodes, 50% gave fewer cascades (N1). With ten,
the same fraction as in 200 nodes, both networks almost always cascaded and no difference
was found (N2). The size effect of study 1 came with a smaller fraction of initial nodes.

## 8. Verification

A second implementation, written with a different algorithm and only the standard
library, rebuilt every network from its saved edges and recomputed all 13,000 runs
of study 1 and all 200,000 runs of study 2 without discrepancies. A third engine, in the
browser simulator, agrees on the same networks, and its own network generator gives similar
cascade rates. Repeating study 1 in full, and the first 200
sets of study 2, in a clean environment gave identical values. All implementations have the same author, so this does not
replace an independent review. See the [reproduction log](../docs/reproduction.md).

## 9. Discussion

Asking whether more or fewer cross-group ties help has no single answer in this model.
Too few keep the message inside its group. Too many leave initial nodes with few shared
contacts, so the message rarely reaches anyone twice. Between them lies a range where both
steps work, and its position depends on the threshold and on the number of initial nodes.
Study 1 compared two points on either side of that range, which is why small changes to the
setting reversed its sign.

The optimum was already known for fractional thresholds and large networks [REF-007,
REF-011]. Here it appears with an absolute threshold, small networks and matched sets, and
it persists when triangles are held fixed.

**Limits**

- Networks have 200 or 400 nodes, four equal groups and equal degrees. Thresholds vary
  only in EXP-12, and only slightly.
- Triangles were controlled, mean distance was not. The control was applied at 10% only.
- Shares were tested on a grid, so the best share is known only roughly.
- The 50% limit for a cascade and the 90% limit for a filled group are conventions.
  Outcomes near 0 or 1 make the first one matter little.
- Both protocols are internal and were written after seeing their pilots.
- Sharing is permanent by rule, so permanence is not a finding.
- Sharing is not endorsement. The same sentence can be quoted, denied or endorsed.
- One source was read only as an abstract, some were read through automated extraction,
  and there was no systematic search.

## 10. Availability and contributions

Code, configurations, seeds, edges and results are in this repository, which is
currently private. The author is responsible for the content. AI tools were used to
draft code and text and to search the literature. There is no external data and no
human participant. No license has been chosen, so all rights are reserved.
