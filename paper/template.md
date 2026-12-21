# Community Structure and Narrative Sharing in Synthetic Social Networks: A Paired Threshold Simulation

**Author.** Markiyan Filipchuk

**Status.** Draft of an open teaching replication. Self-reviewed only, not
submitted, no license chosen. Reference codes refer to
[references.bib](../literature/references.bib).

## Abstract

We ask how far a synthetic message travels when the ties of a network concentrate
inside groups. We compare 800 matched pairs of networks with 200 nodes, equal
degrees and the same five initial sharers, under a rule in which a node shares
after two distinct neighbors have shared. Raising the cross-group share of ties
from 10% to 50% changed the mean share of external nodes reached by
{{EXP-03.mean_difference|pp}} percentage points (95% interval {{EXP-03.ci_low|pp}} to
{{EXP-03.ci_high|pp}}). This small difference does not generalize across our own
variants: it is negative with fewer initial sharers, with larger groups and with a
second way of building the networks, and positive with more initial sharers. The
results describe artificial rules on artificial networks. They say nothing about
beliefs or real platforms.

## 1. Introduction

A message that needs one source to be repeated benefits from any shortcut. A
message that needs confirmation from several sources depends on overlapping ties,
which shortcuts tend to remove [REF-003, REF-004]. Community structure therefore has
two opposed effects: it helps reinforcement inside a group and limits passage
between groups [REF-005, REF-007].

We rebuild this known tension in a small setting that a beginner can check by hand.
**We claim no novelty.** The contribution is a matched design, a protocol frozen
before the main runs, and a second implementation of the calculation.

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
far or farther in most of the settings they studied. Our rule is bootstrap
percolation [REF-008]. The [comparison table](../literature/review.md) lists the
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

## 4. Methods

The outcome is the share of the 150 nodes outside the origin group that have shared
at the end. Both networks of a pair use the same five initial nodes, all in one
group. A separate pilot of 100 pairs set the number of pairs at 800, for a half-width
of about 3 points. The [protocol](../docs/protocol.md) fixed the configuration,
seeds, analysis and reading of the interval before the main runs. It was written
after seeing the pilot, and it is an internal freeze, not an external registration.

We resample pairs 10,000 times and report a 95% BCa interval. Secondary experiments
are descriptive, without correction for multiple comparisons. No run was excluded
and no network failed to generate.

## 5. Results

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
runs became more common on both networks, and most of all at 50%. We have not tested this explanation on new seeds.

## 6. Verification

A second implementation, written with a different algorithm and only the standard
library, rebuilt every network from its saved edges and recomputed all 13,000 runs
without discrepancies. Repeating the whole experiment in a clean environment gave
identical values. Both implementations have the same author, so this does not
replace an independent review. See the [reproduction log](../docs/reproduction.md).

## 7. Discussion

In this setting, more cross-group ties slightly increased mean reach, but the
direction depends on choices that a reader might consider minor. A single
configuration could have supported opposite conclusions, depending on which one was
chosen. The results are consistent with two opposed effects described in earlier
work, reinforcement and reach, whose balance shifts with the initial nodes, the size
and the construction of the network. We did not isolate either effect.

**Limits**

- Networks are small, and all nodes have the same degree and threshold.
- Only two cross-group shares were compared, so no optimum can be located.
- Swaps change cross-group ties, triangles and distances together.
- In the 400-node variant the groups are larger too, while the number of initial
  nodes stays at five.
- Sharing is permanent by rule, so permanence is not a finding.
- Sharing is not endorsement. The same sentence can be quoted, denied or endorsed.
- Several sources were read only as abstracts, and there was no systematic search.

## 8. Availability and contributions

Code, configurations, seeds, edges and results are in this repository, which is
currently private. The author is responsible for the content. AI tools were used to
draft code and text and to search the literature. There is no external data and no
human participant. No license has been chosen, so all rights are reserved.
