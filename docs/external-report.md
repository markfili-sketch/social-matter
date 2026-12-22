# Study 4: results with software and data made by others

[Protocol](protocol-v4.md), frozen in commit `13af8d3` before these results. Files:
`results/v4-main/`. To repeat: `make outside` (about 10 minutes on 4 cores).

## In short

| Question | Answer |
|---|---|
| Is the code right? | **Yes.** Two programs written by others agree with it in every run |
| Does the peak appear on networks we did not design? | **Yes, in simulation**, also with the real ties of 36 villages |
| Does it appear in what really spread among people? | **Not supported.** Neither survey shows it |

![Simulated cascades and real adoption](../figures/v4-main/outside.png)

## Is the code right? (EXP-18)

CyNetDiff repeated all 200,000 runs of study 2, and NDlib 5,400 of them. **No run differed**,
in the sharers inside or outside the origin group or, in NDlib, in the number of steps.
The networks were ours: this checks the rule, not the network generator.

## Networks we did not design (EXP-19, EXP-20)

Runs with a cascade, 2,000 sets for each row. Spreading is still simulated.

| Networks | Low share | Middle share | High share |
|---|---|---|---|
| Random groups from NetworkX | 1% (at 2%) | **89%** (at 10%) | 34% (at 70%) |
| Real ties, 25 Korean villages | 29% (at 5%) | **81%** (at 20%) | 52% (at 70%) |
| Real ties, 11 Brazilian villages | 18% (at 5%) | **57%** (at 20%) | 27% (at 70%) |

All six tests go as predicted (largest adjusted p below 1e-115). People here have unequal
numbers of contacts, unlike in studies 1 and 2. The two ways of failing are the same: few
ties between groups stop the message at the border, many stop it at the start. In EXP-20
only the ties inside villages are real. The program made those between villages.

## What really spread (EXP-21, EXP-22)

| Test | Korea | Brazil |
|---|---|---|
| Odds of adopting after two or more contacts, against one | 1.39, p = 0.023, adjusted 0.14 | 1.19, p = 0.32, adjusted 1 |
| Adoption bends down at the ends of the range of shares | No, p = 0.74 | No, p = 0.37 |
| Rank correlation with the reach the rule predicts | 0.11, p = 0.59 | -0.11, p = 0.76 |

**None of the six tests supports the model.** By the rule fixed in advance, the finding is
not supported on people. In both surveys the estimated curve even bends the other way, far
within what chance gives. The rule does not predict which villages adopted more.

Descriptive, outside the twelve tests: one adopting contact against none gives odds of 1.52
in Korea (p = 0.009) and 1.89 in Brazil (p = 0.001). So people did adopt sooner after a
contact had, and one contact may already matter, which is not the high-threshold case of
our finding. Similar people naming each other could also explain it.

This does not refute the finding either. No village has a share below 21%, so the insulated side was
never observed, villages are few, and the limits listed in the protocol all apply.

## What can be said now

- The simulator computes its rule correctly, as far as two independent programs can tell.
- The peak is a property of the rule on grouped networks, and not of our network generator.
- It remains a statement about a model. We have no evidence that it describes real people.

## Notes

- NDlib needs the package `six` without declaring it, so it is in our requirements.
- The manual of netdiffuseR gives 44% as the lowest adoption in Korea. We compute 42% in
  the lowest village and 44% in the next. The other three extremes match.
- After the freeze only the writing of very small p-values changed: they are now exact
  fractions, as in study 2.

Review status: self-review.
