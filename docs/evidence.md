# Tasks and evidence

"Done" means finished and self-reviewed. Two checks need another person and are **not
done**. They no longer hold back the other tasks (D-22), and the paper states them as limits.

| Task | Done when | Evidence | State |
|---|---|---|---|
| SM01 Roles | Every role has an owner | [roles.md](roles.md) | Done |
| SM02 Question and limits | What is measured and excluded is clear | [charter.md](charter.md) | Done |
| SM03 Repository | A clean installation runs the first test | `requirements.lock`, `Makefile`, `ci.yml` | Done |
| SM04 Vocabulary | Each term has an example and a counterexample | [glossary.md](glossary.md) | Done |
| SM05 Earlier models | Mechanism, result, limits and difference of each source; original work or replication decided | [review.md](../literature/review.md), D-01 | Done |
| SM06 Data | All sources are synthetic | [ethics.md](ethics.md) | Done |
| SM07 Rules and hand cases | Two readers derive the same steps | [model.md](model.md), `tests/test_controls.py` | Done by two programs, and by hand by the project owner |
| SM08 File formats | A valid example passes, an incoherent one is refused | `schemas/`, `records.py`, `tests/test_records.py` | Done |
| SM09 Paired graphs | Degrees, connection and shares as declared; stopping rule tested | `graphs.py`, `tests/test_graphs.py` | Done |
| SM10 Simulator | Hand cases match step by step | `engine.py`, `tests/test_controls.py` | Done |
| SM11 Second implementation | Agrees without importing the engine | `replication/`, `tests/test_cross_check.py` | Done |
| SM12 Language examples | One sentence as quotation, denial and endorsement | [language-examples.md](language-examples.md) | Done |
| SM13 Guide | A reader can explain why sharing may be a denial | [guide.md](guide.md) | Written. **Not tested with an outside reader** |
| SM14 Two networks side by side | Values on screen equal the file | `dashboard/`, `simulator/`, their tests | Done |
| SM15 Pilot | Variability, degenerate cases, costs, anomalies | [pilot-report.md](pilot-report.md) | Done |
| SM16 Protocol | One commit freezes everything | [protocol.md](protocol.md), commit `737264f` | Done |
| SM17 Main runs | Every planned run has a result or an error | `results/main/` | Done |
| SM18 Analysis | Tables and figures come from saved results | `analysis/`, `figures/main/` | Done |
| SM19 Reproduction | A clean environment gives the same tables | [reproduction.md](reproduction.md), `reproduce.yml` | Done |
| SM20 Interactive demonstration | Pilot, official and free runs are distinct | `dashboard/`, `simulator/` | Done |
| SM21 Paper and guide | Every conclusion points to data or a source | [paper.md](../paper/paper.md), `paper/claims.csv` | Done |
| SM22 Review of the conclusions | Objections, limits and corrections recorded | [review-report.md](review-report.md) | Self-review done. **No independent review** |
| SM23 Release package | Version, credits, instructions, files and license decision verified | [release-checklist.md](release-checklist.md) | Done, no license granted |
| Study 2 | Protocol frozen, all runs recomputed | [protocol-v2.md](protocol-v2.md), `results/v2-main/` | Done |
| Study 3 | Protocol frozen, all runs recomputed | [protocol-v3.md](protocol-v3.md), [pilot](pilot-report-v3.md), `results/v3-main/` | Done |
| Study 4 | Protocol frozen, outside programs agree, real data tested and reported whatever the result | [protocol-v4.md](protocol-v4.md), [report](external-report.md), `results/v4-main/` | Done. Finding **not supported** on real adoption |
| Study 6 | Protocol frozen, odds ratios recomputed by a second program, reported whatever the result | [protocol-v6.md](protocol-v6.md), [report](states-report.md), `results/v6-main/` | Done. Two-contact rule **not supported** on laws of the US states |
| General engine and scenarios | Three implementations agree | [engine.md](engine.md), [scenarios.md](scenarios.md), `tests/test_graphdyn.py` | Done |
| Simulator | Checked in a real browser | `simulator/test/browser.cjs`, `tests/test_simulator.py` | Done |
