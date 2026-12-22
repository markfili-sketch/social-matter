# Protocol, study 3

Frozen by the commit that adds this file and `configs/v3-main.toml`. The main runs start
after that commit. Studies 1 and 2 stay unchanged. This is an internal freeze, not an
external registration.

## Question

Does the best share of cross-group ties depend on how ties are arranged *inside* groups,
when every tie between groups stays exactly the same?

An external review of the repository (2026-12-22) proposed the question. It found, in two
series of 2,000 sets with the browser engine, that swapping inner ties moved the most
frequent cascade from 20% to 10%. We repeated both series and got the same numbers. **Both
series, and our pilot, count as already seen.** They chose the question, the shares and
the direction. They are not part of the evidence.

## The confounder to remove

The review used a fixed number of tries. Most tries fail when few ties are inner, so the
same number of tries changes less at high cross-group shares. In our pilot it replaced
73% of inner ties at 10%, 71% at 20%, and in a first look 46% at 70%. The main treatment
therefore fixes the **result**: swaps go on until 80% of the original inner ties are gone.

## Design

3,000 sets, k=2, permanent sharing. Network seeds from 800000 and initial seeds from
810000, never used before. A set has one origin group, which rotates, and one random order
of its nodes. Three, five or ten initial nodes are the first of that order.

| Arm | Construction |
|---|---|
| base | As in study 2: ring lattices, then swaps that only add cross-group ties |
| replaced-R | Swaps of two ties inside the same group until a share R of the original inner ties is gone, at most two ties beyond |
| tries | The same swaps, with five tries per tie of the network |

Every treated network has the same neighbors in other groups and the same number of
neighbors for every node. The second implementation checks this on every network.

| ID | Content |
|---|---|
| EXP-13 | 3 initial nodes, nine shares, base and replaced-0.8 |
| EXP-14 | 3 initial nodes, 10% and 20%, tries, replaced-0.2 and replaced-0.5 |
| EXP-15 | 5 and 10 initial nodes, 10% and 20% |
| EXP-16 | The whole origin group starts, nine shares: only the passage between groups is left |
| EXP-17 | 3 initial nodes, 10% and 20%, on groups of 20, 40, 60 and 80; on groups with degree 6 and 10; on networks that start random instead of from lattices |

A cascade is at least 50% of the nodes outside the origin group, as in study 2. Each run
also records when a node outside first shares, when 90% of the origin group and 50% of
the outside share, and how many nodes share at the first step. A time that never comes is
left empty; `outcome` says why.

## Primary test

$$D=(Y_{R,20}-Y_{R,10})-(Y_{B,20}-Y_{B,10})$$

for each set, where $Y$ is 1 for a cascade, $B$ is the base and $R$ is replaced-0.8, with
three initial nodes. The test is the exact two-sided sign-flip test on the 3,000 values:
under the null, $D$ and $-D$ are equally likely. The 95% interval is the mean plus or
minus 1.96 standard errors. We say the effect of the share **depends on inner ties** only
if p < 0.05 and the interval leaves out zero.

## Secondary tests

Nine tests, adjusted together with the Holm method.

| ID | Contrast | Question |
|---|---|---|
| A1 | $D$ with `tries` | Does the original version of the treatment agree? |
| A2 | Base, 20% minus 10% | Which share is better before the change? |
| A3 | Replaced-0.8, 20% minus 10% | And after it? |
| A4, A5 | Replaced-0.8 minus base at 10%, and at 50% | Does the same change help at one share and harm at another? |
| B1, B2 | $D$ with 5 and with 10 initial nodes | Does it need few initial nodes? |
| B3, B4 | $D$ with unequal groups, with unequal degrees | Does it hold on other networks? |

"The best share moves from 20% to 10%" is stated only if A2 is significant and positive
and A3 is significant and negative. $D$ alone does not show it.

## Controls

- **Z**: $D$ on networks that start random. Their inner ties are already mixed, so $D$
  should be near zero. If its interval leaves out zero, the swaps have an effect of their
  own and the primary result must be read with that in mind.
- **E**: with the whole group starting, replaced-0.8 minus base at 10%. Inner ties of the
  origin group cannot matter here. We call the passage between groups *unchanged* only if
  the 95% interval lies within 5 points of zero.

The second row reports an interval, not proof of equality. Everything else, including the
curves over nine shares and the smaller doses, is descriptive.

## Sample size

In the pilot (300 sets) the standard deviation of $D$ was 0.54. An interval of plus or
minus 2 points needs about 2,800 sets. We use 3,000.

## Failures and reproduction

A treated network that falls apart is drawn again, up to 20 times, and the number is
recorded. A set that cannot be built stays as failed. No run is excluded for its result.
Runs always end, because sharing is permanent. The second implementation must match every
run and every test, or results are withheld. The first 100 sets are repeated on GitHub.
Results are reported whatever their sign.
