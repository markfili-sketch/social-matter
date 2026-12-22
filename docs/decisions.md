# Decision log

| ID | Date | Decision | Reason and alternatives |
|---|---|---|---|
| D-01 | 2026-12-21 | The project is an **open teaching replication** (SM05). It claims no novelty. Decided by the project owner. | Earlier work already covers absolute thresholds, degree-preserving rewiring and communities. An original contribution would need a variant not covered there and a wider search. |
| D-02 | 2026-12-21 | One person fills all roles; reviews are self-reviews. | See `docs/roles.md`. |
| D-03 | 2026-12-21 | Work is merged after CI passes on the branch, without a pull request for every step. | One contributor. |
| D-04 | 2026-12-21 | `runs.csv` has columns beyond the plan: `n_initial`, `arm`, `final_share`, `final_inactive_share`, `exposed_share`, `groups_reached`, `steps_to_stop`, `note`. | Needed for the secondary measures of section 4.4 and for EXP-06. |
| D-05 | 2026-12-21 | EXP-05 starts from a random regular graph and reduces cross-group ties. | It reaches the same shares without ever building a lattice. |
| D-06 | 2026-12-21 | 800 pairs per experiment in the main runs. | Pilot variability and a 3-point margin. See `docs/pilot-report.md`. |
| D-07 | 2026-12-21 | The frozen protocol is commit `737264f`. The tag `protocol-v1` named in it could not be pushed and exists only locally. | The hosting access used for this work refuses tags. The commit hash identifies the same content. |
| D-08 | 2026-12-21 | After the freeze, worker processes start with `spawn` (`8acdaeb`), before the main runs. | Avoids a deadlock risk. Results do not depend on the number of workers, and a test checks it. |
| D-09 | 2026-12-21 | `analysis/exploratory.py` was added after seeing the main results. | It describes how runs stay small. It is labeled exploratory everywhere. |
| D-10 | 2026-12-21 | No license for now: all rights reserved, repository private. Decided by the project owner. | MIT with CC BY 4.0, and GPL-3.0 with CC BY-SA 4.0, were considered. SM23 stays open. |
| D-11 | 2026-12-21 | Version 2 of the protocol, frozen in commit `284d0ea`. Version 1 is kept unchanged. | An external critique of version 1, forwarded by the project owner, listed weaknesses that needed new experiments. |
| D-12 | 2026-12-21 | Edges of version 2 are not committed (66 MB). They are rebuilt from the seeds, and the manifest keeps their checksum. | Repository size. The second implementation checked all of them before removal. |
| D-13 | 2026-12-21 | The browser simulator is the main interface for new users. The Streamlit dashboard stays for the saved results of version 1. | It needs no installation. |
| D-14 | 2026-12-21 | The repository is public. No license is granted, so all rights stay reserved. Decided by the project owner. Replaces the visibility part of D-10. | |
| D-15 | 2026-12-21 | Reversible sharing and competing messages are built now, before M4 is closed, because the project owner asked for an advanced simulator. The other extensions of section 10 stay frozen. | Waiting for M4 would leave the simulator limited to one rule. New results are labeled exploratory. |
| D-16 | 2026-12-21 | The general engine is a separate package, `graphdyn`, without social terms. The engine of studies 1 and 2 is unchanged. | One engine for both would put published results at risk with each new rule. Other fields can add their own package. |
| D-17 | 2026-12-22 | The defects found by an external review of commit `ead480e` are fixed. Rows of studies 1 and 2 are unchanged. Only the p-values in `results/v2-main/tests.csv` are written again, from exact fractions in scientific notation. | Two values were stored as zero. No decision changes. |
| D-18 | 2026-12-22 | A run that hits the step limit no longer counts as a failed cascade. | It has no final state. The table shows bounds instead. |
| D-19 | 2026-12-22 | Study 3 has its own runner and a protocol frozen in commit `79fca6c`, before its main runs. Its edges are rebuilt from the seeds. | The review found that ties inside groups may move the best share. |
| D-20 | 2026-12-22 | From study 3 on, ignition and passage are reported as two separate questions. | THM-007: they are separate in the model, and one curve hides which of the two moved. |
