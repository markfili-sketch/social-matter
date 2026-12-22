# Community Structure and Narrative Sharing in Synthetic Social Networks: A Paired Threshold Simulation

**Author.** Markiyan Filipchuk

**Status.** Open teaching replication, version 0.3.0, December 2026. **Not reviewed by anyone
outside the project**, not submitted to a journal. All rights reserved.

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
k=3 and with mixed thresholds, at different shares. With few cross-group ties, the message fills its group
and reaches too few others. With many, it fails to start. When triangles
are held fixed, the loss from 10% to 50% remains with three initial nodes.
A third study, with
3,000 new sets, replaced 80% of the ties inside groups and kept every tie between groups. The
gain from raising the cross-group share from 10% to 20% changed by {{v3:D:difference|pp}} points (95% interval {{v3:D:ci_low|pp}} to
{{v3:D:ci_high|pp}}), and the better of 10% and 20% switched from 20% to 10%. The arrangement inside groups acts mostly
on whether the message fills its first group.
Two programs written by others agree with ours on the rule, and the peak also appears in simulations
that use the real ties of 36 villages. It does not appear in what people there really adopted, and
667 policies of the US states do not show that two contacts are needed.
The intermediate optimum was already known and we claim no novelty. The results describe artificial
rules. We have no evidence that they describe real people, and they say nothing about beliefs or real platforms.

## 1. Introduction

A message that needs one source to be repeated benefits from any shortcut. A
message that needs confirmation from several sources depends on overlapping ties,
which shortcuts tend to remove [REF-003, REF-004]. Community structure therefore has
two opposed effects: it helps reinforcement inside a group and limits passage
between groups [REF-005, REF-007].

We rebuild this known tension in a small setting that a beginner can check by hand.
**We claim no novelty.** Nematzadeh and co-authors look for the community strength that
needs the fewest initial nodes, with a fractional rule. We fix their number and measure
how often cascades happen, with an absolute rule. Wan and co-authors show how much such
comparisons depend on the rule. The contribution is a matched design, three protocols frozen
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
Our rule is bootstrap percolation [REF-008]. On two coupled random communities, ties inside
decide how many jumps the process makes, and ties between decide whether the jumps happen
together [REF-017]. Stegehuis and co-authors [REF-016] found that the exact structure inside
communities barely matters when communities are dense, and expected sparse ones to matter
more. We found these last two sources after study 3. The [comparison table](../literature/review.md) lists the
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
| Triangles | {{lattice50-low.triangles|two}} | {{lattice50-high.triangles|two}} |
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
external nodes shared), **border** (no cascade, at least 90% of the origin group shared;
the message may still have reached some outside nodes)
or **ignition** (no cascade, less than 90% of the origin group shared).

**Triangle control.** Starting from the 10% network, we rewired only within-group edges
until the triangle count matched the 50% network of the same set (means
{{matched.triangles|two}} and {{matched.goal|two}}). Cross-group edges did not change. The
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

**An intermediate share beats both extremes** in all four settings tested: k=2 with three
and with five initial nodes, k=3 with fifteen, and mixed thresholds with three. The tests
compare one middle share with a low and a high one. They do not rank neighboring points of
the grid. With mixed thresholds, 10% and 20% cannot be told apart (44 sets gained, 47 lost).
With ten initial nodes and k=2 there is a plateau: every run cascades from 20% to 70%.
Only speed changes there, and the median number of steps falls from 8 to 5.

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
cascade had filled the origin group. Of these, 43 reached nobody outside and 127 reached
someone but not half. At 50%, none of {{v2:F2:sets|int}} did: all ended with
less than 90% of the origin group, and in 67 of them somebody outside shared. Both tests have adjusted p < 0.0001. When the whole origin group starts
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

## 8. Study 3: ties inside groups

Studies 1 and 2 build every group from a ring lattice. An unsigned review of the repository,
forwarded to the author, found, in the browser engine, that shuffling ties *inside* groups moved the most frequent
cascade from 20% to 10% cross-group ties. Its two series, and our pilot, count as already
seen. The [third protocol](../docs/protocol-v3.md) was frozen before 3,000 new sets and
186,000 runs.

**Treatment.** We swap two ties only when all four ends are in the same group, until 80% of
the original inner ties are replaced. Every node keeps its degree and exactly the same
neighbors in other groups. A fixed number of tries, as in the review, changes fewer inner
ties at high cross-group shares, so it is only a secondary arm.

**Primary test.** For each set,
$D=(Y_{R,20}-Y_{R,10})-(Y_{B,20}-Y_{B,10})$, where $Y$ is 1 for a cascade, $B$ is the base
and $R$ the treated network, with k=2 and three initial nodes. The mean is
{{v3:D:difference|pp}} points (95% interval {{v3:D:ci_low|pp}} to {{v3:D:ci_high|pp}}, exact
sign-flip p {{v3:D:p_value|p}}). The effect of the cross-group share depends on how ties are
arranged inside groups.

| Test | Comparison | Difference (points) | 95% interval | Adjusted p |
|---|---|---|---|---|
| A1 | $D$ with a fixed number of tries | {{v3:A1:difference|pp}} | {{v3:A1:ci_low|pp}} to {{v3:A1:ci_high|pp}} | {{v3:A1:p_adjusted|p}} |
| A2 | Base: 20% minus 10% | {{v3:A2:difference|pp}} | {{v3:A2:ci_low|pp}} to {{v3:A2:ci_high|pp}} | {{v3:A2:p_adjusted|p}} |
| A3 | Treated: 20% minus 10% | {{v3:A3:difference|pp}} | {{v3:A3:ci_low|pp}} to {{v3:A3:ci_high|pp}} | {{v3:A3:p_adjusted|p}} |
| A4 | At 10%: treated minus base | {{v3:A4:difference|pp}} | {{v3:A4:ci_low|pp}} to {{v3:A4:ci_high|pp}} | {{v3:A4:p_adjusted|p}} |
| A5 | At 50%: treated minus base | {{v3:A5:difference|pp}} | {{v3:A5:ci_low|pp}} to {{v3:A5:ci_high|pp}} | {{v3:A5:p_adjusted|p}} |
| B1 | $D$ with 5 initial nodes | {{v3:B1:difference|pp}} | {{v3:B1:ci_low|pp}} to {{v3:B1:ci_high|pp}} | {{v3:B1:p_adjusted|p}} |
| B2 | $D$ with 10 initial nodes | {{v3:B2:difference|pp}} | {{v3:B2:ci_low|pp}} to {{v3:B2:ci_high|pp}} | {{v3:B2:p_adjusted|p}} |
| B3 | $D$ with groups of 20, 40, 60 and 80 | {{v3:B3:difference|pp}} | {{v3:B3:ci_low|pp}} to {{v3:B3:ci_high|pp}} | {{v3:B3:p_adjusted|p}} |
| B4 | $D$ with degrees 6 and 10 | {{v3:B4:difference|pp}} | {{v3:B4:ci_low|pp}} to {{v3:B4:ci_high|pp}} | {{v3:B4:p_adjusted|p}} |
| Z | $D$ on networks that start random | {{v3:Z:difference|pp}} | {{v3:Z:ci_low|pp}} to {{v3:Z:ci_high|pp}} | control |
| E | Whole group starts, at 10%: treated minus base | {{v3:E:difference|pp}} | {{v3:E:ci_low|pp}} to {{v3:E:ci_high|pp}} | control |

**The better of the two shares switches.** Before the change, 20% gives more cascades than 10% (A2). After
it, 10% gives more than 20% (A3). By the frozen rule, both had to hold for this statement.
The same change helps at 10% (A4) and harms at 50% (A5).

**Where this holds.** $D$ keeps its sign in every secondary test. With five and ten initial
nodes it is small, because almost every run fills its group. With unequal groups the
effect depends on inner ties too (B3), yet 20% stays ahead of 10% after the change
({{v3:EXP-17-unequal:unequal:0.20:replaced-0.8:cascade_share|pct0}} against {{v3:EXP-17-unequal:unequal:0.10:replaced-0.8:cascade_share|pct0}}). So the *dependence* is general in our
tests, and the *switch* is not. On networks that start random the change
does nothing (Z), which suggests that the swaps have no effect of their own. Replacing
only 20% of inner ties already gives most of the effect at 10%
({{v3:EXP-13:0.10:base:cascade_share|pct0}} to {{v3:EXP-14:0.10:replaced-0.2:cascade_share|pct0}}, against {{v3:EXP-13:0.10:replaced-0.8:cascade_share|pct0}} for the full change).

**Two questions instead of one.** If all starters lie in one group, a run that fills the
group ends exactly like a run where the whole group starts
([THM-007](../docs/model.md)). A cascade therefore splits into *ignition* (do these
starters fill their group?) and *passage* (does a full group reach the others?).

| Share of runs | 2% | 5% | 10% | 20% | 30% | 40% | 50% | 60% | 70% |
|---|---|---|---|---|---|---|---|---|---|
| Cascade, base | {{v3:EXP-13:0.02:base:cascade_share|pct0}} | {{v3:EXP-13:0.05:base:cascade_share|pct0}} | {{v3:EXP-13:0.10:base:cascade_share|pct0}} | {{v3:EXP-13:0.20:base:cascade_share|pct0}} | {{v3:EXP-13:0.30:base:cascade_share|pct0}} | {{v3:EXP-13:0.40:base:cascade_share|pct0}} | {{v3:EXP-13:0.50:base:cascade_share|pct0}} | {{v3:EXP-13:0.60:base:cascade_share|pct0}} | {{v3:EXP-13:0.70:base:cascade_share|pct0}} |
| Cascade, treated | {{v3:EXP-13:0.02:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.05:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.10:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.20:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.30:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.40:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.50:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.60:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-13:0.70:replaced-0.8:cascade_share|pct0}} |
| Ignition: origin group filled, base | {{v3:EXP-13:0.02:base:filled_share|pct0}} | {{v3:EXP-13:0.05:base:filled_share|pct0}} | {{v3:EXP-13:0.10:base:filled_share|pct0}} | {{v3:EXP-13:0.20:base:filled_share|pct0}} | {{v3:EXP-13:0.30:base:filled_share|pct0}} | {{v3:EXP-13:0.40:base:filled_share|pct0}} | {{v3:EXP-13:0.50:base:filled_share|pct0}} | {{v3:EXP-13:0.60:base:filled_share|pct0}} | {{v3:EXP-13:0.70:base:filled_share|pct0}} |
| Ignition, treated | {{v3:EXP-13:0.02:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.05:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.10:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.20:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.30:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.40:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.50:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.60:replaced-0.8:filled_share|pct0}} | {{v3:EXP-13:0.70:replaced-0.8:filled_share|pct0}} |
| Passage: whole group starts, base | {{v3:EXP-16:0.02:base:cascade_share|pct0}} | {{v3:EXP-16:0.05:base:cascade_share|pct0}} | {{v3:EXP-16:0.10:base:cascade_share|pct0}} | {{v3:EXP-16:0.20:base:cascade_share|pct0}} | {{v3:EXP-16:0.30:base:cascade_share|pct0}} | {{v3:EXP-16:0.40:base:cascade_share|pct0}} | {{v3:EXP-16:0.50:base:cascade_share|pct0}} | {{v3:EXP-16:0.60:base:cascade_share|pct0}} | {{v3:EXP-16:0.70:base:cascade_share|pct0}} |
| Passage, treated | {{v3:EXP-16:0.02:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.05:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.10:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.20:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.30:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.40:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.50:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.60:replaced-0.8:cascade_share|pct0}} | {{v3:EXP-16:0.70:replaced-0.8:cascade_share|pct0}} |

![Study 3](../figures/v3-main/curves.png)

*Figure 5. Cascades, and the two steps behind them, before and after the change inside groups.*

In this table, from 20% cross-group ties a full group always reached the others, so there the cascade
curve *is* the ignition curve. Below 20%, passage sets the limit. The change inside groups
acts mostly on ignition. On passage at 10% it adds {{v3:E:difference|pp}} points, which is within the
5-point margin set in advance, though not zero (E). At 5% it adds about 6 points. In all 129,329 cascades of this study,
as in all 108,990 of study 2, every node of the origin group shared.

This changes how we read study 2. The rise on the left is a property of the ties between
groups. The height and the slope of the fall depend on how each group is tied inside,
which our ring lattices had fixed without saying so. A possible reason, not tested, is that
a few shortcuts inside a group bring distant starters within reach of each other, while
at high shares too few inner ties are left for shuffled ones to overlap.

The change alters triangles, distances and shared neighbors together, so we do not say
which of them matters.

## 9. Verification

A second implementation, written with a different algorithm and only the standard
library, rebuilt every network from its saved edges and recomputed all 13,000 runs
of study 1, all 200,000 runs of study 2 and all 186,000 runs of study 3 without discrepancies. A third engine, in the
browser simulator, agrees on the same networks, and its own network generator gives similar
cascade rates. Repeating study 1 in full, the first 200
sets of study 2 and the first 100 of study 3 in a clean environment gave identical values. All implementations have the same author, so this does not
replace an independent review. See the [reproduction log](../docs/reproduction.md).

## 10. Checks with software and data made by others

Two later studies, each with a protocol frozen before its results, leave our own programs and
networks. Full tables are in the reports of [study 4](../docs/external-report.md) and
[study 6](../docs/states-report.md).

**Software.** CyNetDiff repeated all 200,000 runs of study 2 and NDlib 5,400 of them. No run
differed. This checks the rule, not the networks, which were ours.

**Networks we did not design.** Spreading is still simulated here, with k=2 and three starters. With random
groups drawn by NetworkX, cascades happen in 1% of runs at 2% cross-group ties, 89% at 10%
and 34% at 70%. We then took the real ties inside villages from two published surveys and
swapped some for ties between villages. Cascades go from 29% to 81% to 52% with 25 Korean villages, and
from 18% to 57% to 27% with 11 Brazilian ones, at 5%, 20% and 70%. All six tests hold after
adjustment.

**What people really adopted.** The same surveys record who adopted family planning in Korea
and hybrid corn in Brazil. None of six tests supports the model. Adoption was not higher in
villages with an intermediate share of ties between communities (p = 0.74 and 0.37), and the
reach predicted by the rule did not tell which villages adopted more. The odds of adopting
after two contacts rather than one were 1.39 in Korea (adjusted p = 0.14) and 1.19 in Brazil.
No village had a share below 21%, so the insulated side of the peak was not observed.

**Laws of the US states.** In 667 policies of the State Policy Innovation and Diffusion database
(DOI 10.7910/DVN/CVYSR7), states adopted more often after two or more bordering states had, rather than one
(odds 1.42), also within regions. But the second neighbor added no more than the first (ratio 0.99, 95%
interval 0.90 to 1.08). Our rule says that the first does nothing. This test needed three
results and got two, so the two-contact rule is not supported. With one map, it says nothing
about the peak.

![Simulated cascades and real adoption](../figures/v4-main/outside.png)

*Figure 6. Left, cascades in simulations on networks we did not design. Right, real adoption
in each village against the share of ties between its communities.*

## 11. Discussion

Asking whether more or fewer cross-group ties help has no single answer in this model.
Too few keep the message inside its group. Too many leave initial nodes with few shared
contacts, so the message rarely reaches anyone twice. Between them lies a range where both
steps work, and its position depends on the threshold and on the number of initial nodes.
Study 1 compared two points on either side of that range, which is why small changes to the
setting reversed its sign.

Study 3 adds that this position also depends on something the construction usually hides:
how ties are arranged inside each group. One curve mixes two questions, and it is clearer
to ask them separately. This does not contradict Stegehuis and co-authors [REF-016], where communities are dense. Here a
node has at most eight neighbors among the 49 others of its group, and three starters must
find a common one.

The optimum was already known for fractional thresholds and large networks [REF-007,
REF-011]. Here it appears with an absolute threshold, small networks and matched sets, and
the loss from 10% to 50% remains when triangles are held fixed. Whether the whole curve
keeps its shape at a fixed triangle count was not tested.

The checks in section 10 separate two claims. The peak follows from the rule on
grouped networks, whoever builds the networks or writes the program. Whether people or
institutions follow such a rule is another matter, and the records we tried do not show it.

**Limits**

- Networks have 200 or 400 nodes and four groups. Unequal groups and degrees appear only in
  two secondary tests of study 3. Thresholds vary only in EXP-12, and only slightly.
- Triangles were controlled, mean distance was not. The control was applied at 10% only.
- Shares were tested on a grid, so the best share is known only roughly.
- The 50% limit for a cascade and the 90% limit for a filled group are conventions.
  Outcomes near 0 or 1 make the first one matter little.
- The three protocols are internal and were written after seeing their pilots. Study 3 also
  knew the direction from the review that suggested it.
- The real records come from few villages and one map, nobody assigned the shares, and neighbors may be
  alike without influencing each other. They fail to support the model and do not refute it.
- Sharing is permanent by rule, so permanence is not a finding.
- Sharing is not endorsement. The same sentence can be quoted, denied or endorsed.
- **No person outside the project has checked the model, the code, the conclusions or the
  guide.** The agreement of three programs by the same author does not replace that,
  and neither do two outside programs that check only the rule.
- Some sources were read through automated extraction, one through an abstract and a summary [REF-017],
  one only as an abstract [REF-006],
  and there was no systematic search.

## 12. Availability and contributions

Code, configurations, seeds and results are in this public repository. The edges of study 1
are stored. Those of studies 2 and 3 are rebuilt from the seeds, and a checksum confirms them. The author is responsible for the content. AI tools were used to
draft code and text and to search the literature. Studies 1 to 3 use no
external data. Studies 4 and 6 use published records, which are downloaded and not copied here. One
is a survey of people, identified by numbers only. The external ethics review that our own
rules asked for was [not done](../docs/ethics.md). No license has been chosen, so all rights are reserved.

## References

@@REFERENCES@@
