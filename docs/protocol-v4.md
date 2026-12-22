# Protocol of study 4: software and data made by others

Frozen by the commit that adds this file, before any result below was computed or seen.
This is an internal freeze, not an external registration. Studies 1 to 3 stay unchanged.

Two different questions, never to be mixed:

1. **Is our code right?** The same rule runs in programs written by other people (EXP-18).
   Full agreement says nothing about real people.
2. **Does the finding hold outside our networks?** First on networks we did not design
   (EXP-19, EXP-20), where spreading is still simulated. Then on what really spread in
   real villages (EXP-21, EXP-22). Only the last two can test the finding on people.

The finding: with a threshold of two contacts, spreading is best at an intermediate share
of ties between groups.

## Sources

| Source | License | Use |
|---|---|---|
| NDlib 6.0.1 | BSD-2-Clause | Threshold rule |
| CyNetDiff 0.1.18 | MIT | Threshold rule |
| NetworkX 3.7 | BSD-3-Clause | Random groups in EXP-19 |
| netdiffuseR, commit `8558472` | MIT | Two village surveys |

The surveys: 1,047 married women in 25 Korean villages, 11 years of adoption of family
planning (Rogers and Kincaid 1981), and 692 farmers in 11 Brazilian communities, 20 years
of adoption of hybrid corn (Rogers and others 1970). Each person named others in the same
village. The person's identity is a number. The files are downloaded, checked and used
locally. This repository publishes totals for villages and tests, never rows about a person.

**What was already seen.** The ties, and every measure that uses ties alone. The package
manual gives the highest and lowest adoption over all villages (Korea 83% and 44%, Brazil
98% and 29%), without saying which villages. The code for EXP-21 was tried on adoption
years shuffled at random. EXP-18 was tried on eight sets, and all runs agreed.

## Experiments

**EXP-18, the code.** All 200,000 runs of study 2 in CyNetDiff, and EXP-07 of the first
200 sets (5,400 runs) in NDlib. Prediction: the final sharers inside and outside the origin
group match in every run, and in NDlib the number of steps too. One difference is a failure.

**EXP-19, random groups.** 2,000 sets. Networks from `random_partition_graph` of NetworkX:
four groups of 50, 8 contacts on average, unequal degrees. k=2, three starters in one
group, nine shares from 2% to 70%. Inside a group ties are random, so by study 3 the best
share should be lower than in study 2: the middle value tested is 10%, not 20%.

**EXP-20, real ties.** 2,000 sets for each survey. Four villages drawn at random are the
groups, with their real ties. Swaps then replace ties inside villages with ties between
them, so each person keeps the same number of contacts. Same rule, starters and shares.
Middle value 20%, as in study 2. Ties inside are real. Ties between are not.

**EXP-21, the premise.** Did people adopt sooner after *two or more* of the people they had
named adopted, compared with *one*? Mantel-Haenszel odds ratio over person-years at risk,
among people who named at least two, within village, year, and few or many people named.
The p-value exchanges adoption years 10,000 times inside village and number of names.
If two contacts are no better than one, the rule does not describe this diffusion.

**EXP-22, the finding on people.** For each village: communities by greedy modularity on
its ties, the share of ties between communities, and the part of the village that adopted.
Prediction: a curve that bends down (negative squared term), and a positive rank
correlation between adoption and the reach the rule predicts on that village's ties (k=2,
three random starters, 1,000 draws). P-values exchange villages 10,000 times.

## Tests

Twelve two-sided tests, 5% after Holm adjustment over all of them:

| Tests | Prediction |
|---|---|
| EXP-19, two exact McNemar tests | More cascades at 10% than at 2%, and than at 70% |
| EXP-20, two for each survey | More cascades at 20% than at 5%, and than at 70% |
| EXP-21, one for each survey | Odds ratio above 1 for two or more against one |
| EXP-22, two for each survey | Curve bends down; rank correlation above 0 |

A simulated setting supports the finding only if both of its tests do. **The finding is
supported on people only if EXP-21 and the curve of EXP-22 are both supported in the same
survey.** Everything else is descriptive, including one contact against none, and the
correlation of adoption with the mean number of contacts.

## Limits known before the results

- Real shares run from 25% to 52% in Korea and 22% to 47% in Brazil. The insulated side,
  near 5%, is not observed. EXP-22 can show a fall at high shares, hardly a rise from low ones.
- Few villages. With invented data where adoption falls by 20 points at both ends and
  villages differ by 10 points for other reasons, the curve test succeeds in about 65% of
  cases in Korea and 38% in Brazil, before the Holm adjustment. No effect found is not
  evidence of no effect.
- Villages were not assigned a share. Any pattern may come from wealth, distance or age.
- In EXP-21 similar people name each other, and may adopt together without any influence.
- Communities come from an algorithm and are smaller than our groups of 50.
- Sets of EXP-20 reuse the same villages. The tests speak about these villages only.
- Naming a contact in 1973 or 1966 is taken as a tie that existed all along.
