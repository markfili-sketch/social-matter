# Decision log

| ID | Date | Decision | Reason and alternatives |
|---|---|---|---|
| D-01 | 2026-12-21 | The project is an **open teaching replication** (SM05). It claims no novelty. Decided by the project owner. | Earlier work already covers absolute thresholds, degree-preserving rewiring and communities. An original contribution would need a variant not covered there and a wider search. |
| D-02 | 2026-12-21 | One person fills all roles; reviews are self-reviews. | See `docs/roles.md`. |
| D-03 | 2026-12-21 | Work is merged after CI passes on the branch, without a pull request for every step. | One contributor. |
| D-04 | 2026-12-21 | `runs.csv` has columns beyond the plan: `n_initial`, `arm`, `final_share`, `final_inactive_share`, `exposed_share`, `groups_reached`, `steps_to_stop`, `note`. | Needed for the secondary measures of section 4.4 and for EXP-06. |
| D-05 | 2026-12-21 | EXP-05 starts from a random regular graph and reduces cross-group ties. | It reaches the same shares without ever building a lattice. |
| D-06 | 2026-12-21 | 800 pairs per experiment in the main runs. | Pilot variability and a 3-point margin. See `docs/pilot-report.md`. |
