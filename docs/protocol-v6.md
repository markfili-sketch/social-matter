# Protocol of study 6: laws spreading between the US states

Frozen by the commit that adds this file, before any result on the real records was
computed or seen. This is an internal freeze, not an external registration. Studies 1 to 4
stay unchanged. Number 5 is left to another planned study.

**Question.** Our rule says that one contact does nothing and two are enough. When laws pass
from state to state, does the *second* bordering state that has adopted matter, and does it
matter more than the first?

This tests the premise of the model only. There is one map, so the finding on the
intermediate share of ties between groups **cannot** be tested here.

## Source

State Policy Innovation and Diffusion database, version 1.0 (Boehmke and others, 2018,
DOI 10.7910/DVN/CVYSR7): the year in which each state first adopted each of 728 policies.
We use the copy inside the R package NetworkInference 1.2.5 on CRAN, published under the MIT
license with one of the database's authors among the contributors. The terms of the original
deposit could not be read, because its site did not answer. The file is downloaded, checked
and used locally, and is not added to this repository.

The records are about states, not people, so the external review discussed in
[ethics.md](ethics.md) does not seem necessary. That is our own judgment.

**What was already seen.** The structure of the file, the number of adopters, the first and
last year of each policy, the topics and sources. Adoption was never matched with the
map. We also know that published research on many state policies, some of it on this
database, reports that bordering states tend to adopt after one another, more weakly in
recent decades. So an effect of borders would be no discovery. The comparison of the second
step with the first is what we do not know.

## Method (EXP-30)

- Policies first adopted from 1912 on, when all 48 contiguous states exist.
- A state is at risk from the year after the first adoption until the last one recorded.
  Exposure: how many bordering states adopted in an *earlier* year.
- 105 borders, checked against a published list. Corners that only touch do not count.
- States with at least two borders are compared. The others count as neighbours only.
- Mantel-Haenszel odds ratios, within policy, year, and few (2 to 4) or many (5 or more)
  borders. So a popular policy, or a year in which many adopt, cannot create an effect.

| Test | Question | How chance is measured |
|---|---|---|
| A | Odds of adopting with two or more adopters against one: above 1? | 10,000 maps with the states exchanged, among those with few or many borders. Each state keeps its whole record |
| B | The same, but is it more than states of one region being alike? | The same, exchanging states only inside the four census regions |
| C | Is the second step (exactly two against one) larger than the first (one against none)? | 10,000 resamples of the policies; 95% interval of the ratio of the two odds ratios |

Two-sided tests, 5% after Holm adjustment over the three.

**The two-contact rule is supported only if A, B and C all are.** If A and B hold and C does
not, more neighbours matter, but one is already enough to matter: that is ordinary
contagion and not our rule. If C goes significantly the other way, the rule is contradicted
here.

**Prediction.** The model predicts A, B and C. We expect A to hold, B to be uncertain and C
to fail, because in study 4 one contact already seemed to matter.

Descriptive only: policies from before and after 1980, without uniform laws, and with one
state removed at a time.

A second program, written separately, must give the same odds ratios.

## Trial on invented records

40 sets for each mechanism, 600 invented policies each, unadjusted 5%. Share of sets in which
the test came out above chance (`results/v6-pilot/`):

| Invented mechanism | A | B | C |
|---|---|---|---|
| Nothing spreads | 2% | 0% | 2% |
| Nothing spreads, states of a region are alike | 100% | 0% | 0% |
| Each neighbour adds the same | 100% | 100% | 5% |
| Two neighbours needed | 100% | 100% | 100% |

So A alone proves nothing: likeness inside a region is enough to produce it. Only the last
mechanism passes all three. The invented effects are strong; weaker ones may be missed.

## Limits known before the results

- Neighbours may be alike in ways that regions do not capture. Even all three tests together
  would not prove that one state influenced another.
- States also copy distant ones, federal incentives and national groups. Only borders are seen.
- Test C treats policies as separate. Some come in packages, so its interval may be too narrow.
- Many sources were merged, and a policy missing from a state may be a missing record.
- States are governments. Nothing here speaks about how people share messages.
