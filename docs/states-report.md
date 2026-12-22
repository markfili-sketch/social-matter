# Study 6: laws spreading between the US states

[Protocol](protocol-v6.md), frozen in commit `45c4492` before these results. Files:
`results/v6-main/`. To repeat: `make states` (about 2 minutes).

**Laws do follow borders, but the two-contact rule is not supported.** One bordering state
that has adopted already matters, and the second adds about as much as the first. That is
what ordinary contagion, or likeness between neighbours, looks like. Our rule says that one
contact does nothing.

667 policies, 48 states, 12,616 adoptions among states at risk.

| Test | Result | Expected by chance | p, Holm | Supported |
|---|---|---|---|---|
| A. Two or more adopting neighbours against one | Odds x 1.42 | 0.91 to 1.10 | 0.0006 | Yes |
| B. The same, states exchanged inside regions | Odds x 1.42 | 1.09 to 1.27 | 0.0006 | Yes |
| C. Second step larger than the first | Ratio 0.99, interval 0.90 to 1.08 | 1 | 0.79 | **No** |

By the rule fixed in advance, all three were needed. We had predicted this outcome: A to
hold, B uncertain, C to fail.

## Reading it

- **First step** (one against none, descriptive): odds x 1.33. Chance inside regions gives
  1.09 to 1.28, unadjusted p = 0.007.
- **Second step** (exactly two against one): odds x 1.31.
- In invented records where two contacts were needed, the ratio in test C was about 2.2.
  Here the interval stops at 1.08. A strong two-contact effect is not hidden by lack of data.
- Part of the effect is likeness inside regions: exchanging states inside a region already
  gives odds of 1.18, not 1.

Descriptive checks, without tests:

| Policies | Two or more against one | One against none | Exactly two against one |
|---|---|---|---|
| First adopted before 1980 (280) | 1.46 | 1.24 | 1.35 |
| First adopted from 1980 (387) | 1.37 | 1.41 | 1.27 |
| Without uniform laws (477) | 1.40 | 1.35 | 1.30 |

Removing any one state leaves the three odds ratios between 1.26 and 1.44.

## What this does not show

- That one state *influenced* another. Neighbours may be alike beyond their region.
- Anything about the intermediate share of ties between groups: there is only one map.
- Anything about people sharing messages. States are governments.
- That borders matter for laws is known from earlier research, and is not a finding of ours.

With study 4, two kinds of real records now fail to show the two-contact rule. The model
remains a statement about its own rule.

A second program (`replication/recompute_v6.py`) gives the same odds ratios. It does not
repeat the p-values. Review status: self-review.
