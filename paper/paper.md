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
3.1 percentage points (95% interval 0.5 to
5.7). This small difference does not generalize across our own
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
| Triangles | 874 | 182 |
| Mean distance | 3.76 | 2.85 |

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

**Main comparison.** The mean external share was 90.7% at 10% and
93.8% at 50%, a difference of 3.1 points
(95% interval 0.5 to 5.7). By the frozen rule, the two
constructions differ in favor of the network with more cross-group ties. The
effect is small and the lower end of the interval is close to zero.

The mean hides an all-or-nothing outcome. The message reached at least half of the
external nodes on both networks in 85% of pairs, only at 10% in
5%, only at 50% in 8%, and on neither
in 1%. When it spread on both, the median number of steps was
15 at 10% and
8 at 50%.

![Distribution of outcomes](../figures/main/outcomes.png)

*Figure 1. Final external share in EXP-03. Runs end near 0% or near 100%.*

**Sensitivity.** Differences are in percentage points. The last column gives the
percentage of pairs with wide spread on both networks, only at 10%, only at 50%, and
on neither.

| Experiment | Mean at 10% | Mean at 50% | Difference | 95% interval | Both / only 10% / only 50% / neither |
|---|---|---|---|---|---|
| EXP-03 (main) | 90.7% | 93.8% | 3.1 | 0.5 to 5.7 | 85% / 5% / 8% / 1% |
| EXP-04, 3 initial | 64.8% | 42.9% | −21.9 | −25.5 to −18.5 | 38% / 27% / 5% / 31% |
| EXP-04, 10 initial | 90.8% | 100.0% | 9.2 | 7.4 to 11.3 | 91% / 0% / 9% / 0% |
| EXP-04, k=3 | 0.2% | 0.0% | −0.2 | −0.6 to −0.1 | 0% / 0% / 0% / 100% |
| EXP-04, k=3, 10 initial | 0.5% | 0.5% | 0.0 | −0.3 to 0.4 | 0% / 0% / 0% / 100% |
| EXP-04, 400 nodes | 87.3% | 57.6% | −29.6 | −33.0 to −26.4 | 57% / 30% / 1% / 12% |
| EXP-05, second generator | 95.4% | 85.6% | −9.8 | −12.6 to −6.9 | 81% / 14% / 4% / 0% |
| EXP-06, spread initial nodes | 64.1% | 87.5% | 23.4 | 19.9 to 27.2 | 59% / 5% / 29% / 7% |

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
| EXP-03 (main) | 75 | 74 | 50 | 0 |
| EXP-04, 3 initial | 282 | 54 | 458 | 0 |
| EXP-04, 400 nodes | 102 | 2 | 340 | 0 |
| EXP-05, second generator | 37 | 37 | 116 | 0 |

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
