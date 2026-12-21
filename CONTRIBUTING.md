# Contributing

The plan was written for 15 roles (P01 to P15). One person currently fills all of
them, in sequence.

- Each task is an issue with an `SMxx` code. Work happens on a branch such as
  `sm10/simulator` and reaches `main` through a pull request with passing checks.
- Dependencies constrain when an issue may be closed, not when a draft may start.
- **Every review is recorded as a self-review.** It must not be described as
  independent. An external reviewer is needed before any publication.
- Code in `replication/` is written from the specification and must not import
  `social_matter`.
- A change to the scientific rules is recorded in `docs/decisions.md`.
- Use synthetic data only. Commit no credentials or personal data.
- Reviews go to a role with a matching second area. P01, P05 and P11 review only
  the critical steps.
- A check-in happens every two weeks. Once there is a second reviewer, a pull
  request gets a first comment within 72 hours or is reassigned.
- Section 10 extensions (language analysis, hysteresis, topology and K-theory,
  empirical data) are frozen until milestone M4 is closed.
- Use the full issue template for scientific, code and analysis tasks, and the
  light one for setup and release tasks (SM01, SM03, SM23).
