# Evidence for each task

"Ready" means that the work is done and self-reviewed, and that closing waits for
the task in the last column. Dependencies constrain closing (plan, section 5).

| Task | Evidence | State |
|---|---|---|
| SM01 | [roles.md](roles.md) | Closed |
| SM02 | [charter.md](charter.md) | Closed |
| SM03 | `requirements.lock`, `Makefile`, `.github/workflows/ci.yml` | Closed |
| SM04 | [glossary.md](glossary.md) | Closed |
| SM05 | [literature/review.md](../literature/review.md), decision D-01 | Closed |
| SM06 | [ethics.md](ethics.md) | Closed |
| SM07 | [model.md](model.md), `tests/test_controls.py` | Needs one person to work a case by hand |
| SM08 | `schemas/`, `src/social_matter/records.py`, `data/synthetic/`, `tests/test_records.py` | Ready, after SM07 |
| SM09 | `src/social_matter/graphs.py`, `tests/test_graphs.py` | Ready, after SM08 |
| SM10 | `src/social_matter/engine.py`, `tests/test_controls.py` | Ready, after SM08 |
| SM11 | `replication/`, `tests/test_cross_check.py` | Ready, after SM07 |
| SM12 | [language-examples.md](language-examples.md) | Closed |
| SM13 | [guide.md](guide.md) | Needs an outside reader |
| SM14 | `dashboard/`, `tests/test_dashboard.py` | Ready, after SM08 and SM10 |
| SM15 | [pilot-report.md](pilot-report.md), `results/pilot/` | Ready, after SM09 to SM11 |
| SM16 | [protocol.md](protocol.md), commit `737264f` | Ready, after SM15 |
| SM17 | `results/main/` | Ready, after SM16 |
| SM18 | `analysis/`, `results/main/summary.csv`, `figures/main/` | Ready, after SM17 |
| SM19 | [reproduction.md](reproduction.md), `.github/workflows/reproduce.yml` | Ready, after SM18 |
| SM20 | `dashboard/` | Ready, after SM14 and SM18 |
| General engine | [engine.md](engine.md), [scenarios.md](scenarios.md), `src/graphdyn/`, `replication/dynamics.py`, `tests/test_graphdyn.py`, `tests/test_scenario.py` | Done, self-reviewed |
| Version 2 | [protocol-v2.md](protocol-v2.md), `results/v2-main/`, `tests/test_design_v2.py`, `simulator/`, `tests/test_simulator.py` | Done, self-reviewed |
| Version 3 | [protocol-v3.md](protocol-v3.md), [pilot](pilot-report-v3.md), `results/v3-main/`, `tests/test_study3.py`, `replication/recompute_v3.py` | Done, self-reviewed |
| Review response | [review-report.md](review-report.md), `tests/test_review.py`, `simulator/test/browser.cjs` | Done, self-reviewed |
| SM21 | [paper.md](../paper/paper.md), `paper/claims.csv` | Ready, after SM13 |
| SM22 | [review-report.md](review-report.md) | Ready, after SM21 |
| SM23 | [release-checklist.md](release-checklist.md) | Needs a license decision from the owner |
