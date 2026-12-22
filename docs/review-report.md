# Review of the conclusions (SM22)

**Self-review**, 2026-12-21. Author and reviewer are the same person, so this does
not count as an independent review.

| # | Objection | Check | Outcome |
|---|---|---|---|
| 1 | The main effect may be an artifact of one construction | EXP-05 gives the opposite sign | Accepted. The abstract says the result does not generalize |
| 2 | The interval nearly touches zero | BCa and a separate percentile bootstrap: both lower ends are about 0.5 points | Reported as small, with the interval next to every mention |
| 3 | The mean describes no actual run | Outcomes sit near 0 or 1 | Table of pairs with wide spread added next to the mean |
| 4 | Cross-group ties are not the only thing that changes | Triangles and distances change too | Effects are assigned to the pair of constructions |
| 5 | The protocol was written after the pilot | True | Stated in the paper. Pilot and main seeds do not overlap |
| 6 | Several secondary intervals, no correction | True | Labeled descriptive |
| 7 | The explanation by two ways to fail was found after the fact | True | Labeled exploratory, with no test on new seeds |
| 8 | Both programs may share a misreading | Controls also match hand cases and the distance theorem | Residual risk stays until another person checks |
| 9 | The 400-node variant changes group size and the fraction of initial nodes | True | Listed as a limit |
| 10 | "Narrative" suggests content | The model has no content | Glossary and paper define sharing as a rule |

**Corrections made during the review.** The discussion first presented the two
opposed effects as established. It now says the results are consistent with them.

**Open before publication.** Independent reviewer, comparison of citations with the
published versions, reading of the sources seen only as abstracts, comprehension
test with an outside reader.

# External critique of version 1 (2026-12-21)

The project owner forwarded an analysis of the repository made with an external tool. It
is useful criticism, but it is not an independent human review.

| Criticism | Answer | State |
|---|---|---|
| Edge swaps change triangles and distances together | Triangle control with identical cross-group edges (EXP-08) | Resolved for triangles, open for distance |
| Only two shares, no optimum can be found | Nine shares (EXP-07, 09, 11, 12) | Resolved, to the precision of the grid |
| The mean describes no run; the effect is close to zero | Binary outcome and exact paired tests | Resolved |
| No correction for multiple comparisons | Holm over all 17 tests | Resolved |
| Failure modes not tested on new seeds | F1 and F2 | Resolved, both confirmed |
| 400 nodes with unscaled initial nodes | EXP-10 with ten initial nodes | Resolved |
| k=3 is degenerate | EXP-11 with 10 to 20 initial nodes over the sweep | Resolved |
| Same threshold for all | EXP-12, mixed thresholds | Partly resolved: small variation |
| Same degree for all, small networks, permanent sharing | None | Open, stated as limits |
| Protocol written after the pilot | Also true of version 2 | Open, stated |
| Sources read only as abstracts | Two of three now read, two more added | One left (REF-006); no systematic search |
| No independent review, same author for every implementation | None | **Not done**, no outside person available (D-22) |
| No license | Owner decision D-10 | Open by choice |
| Guide not tried by an outside reader | None | **Not done**, no outside person available (D-22) |

# Second external review (2026-12-22)

The project owner forwarded a longer review of commit `ead480e`. It rebuilt all 24,000
networks and 200,000 runs of study 2 with a separate program and confirmed them. It is not
signed, so we do not count it as the independent human review. We repeated each of its
checks before changing anything. **Every defect we tested was real.**

| Point | Answer | State |
|---|---|---|
| Repeats ignored "starters spread over all groups" | Repeats, chart and export now follow the setting, with their own measure | Fixed, browser test |
| Five correctors asked for, none created | Numbers are capped in view, and the engine refuses impossible ones | Fixed |
| Export differed from what was repeated; hand-picked starters lost | "Copy experiment plan" keeps the real settings. "Copy this run" saves everything, and `social-matter replay` checks it | Fixed |
| The browser shuffle replaced 137 of 160 cross-group ties | All four ends must be in one group. The list of cross-group ties is compared in tests | Fixed |
| Runs at the step limit counted as failures | Counted as unresolved, with bounds | Fixed (D-18) |
| Settings failed only during long runs | `check` tries every setting first, including capacity and loops | Fixed |
| Node 1.7 became node 1 | Refused | Fixed |
| Two p-values stored as zero | Exact fractions, scientific notation | Fixed (D-17), same decisions |
| Comparison by row position, and by whatever length was produced | Tests matched by ID with counts; the number of sets is given | Fixed |
| Inputs missing from the manifest; order of settings changed the draws | Checksums of inputs and engine; draws tied to the field | Fixed |
| "Stops at the border", "optimum" and the triangle claim said too much | Rewritten in README, paper and claims | Fixed |
| Means cut to 182, "private" repository, versions, REF-007 row | Corrected | Fixed |
| Ties inside groups may move the best share | [Study 3](protocol-v3.md), new seeds, controlled intensity | Done, see the paper |
| Shuffle intensity may explain it | Replaced share fixed at 80%; the original version kept as a secondary arm | Done |
| Four-person example, table under the chart, starters by number, narrow screens | Added | Done |
| A mode that shows the saved results of the studies | Not added: README and paper show them | Open |
| Outside reader, independent review | None | **Not done**, no outside person available (D-22) |
