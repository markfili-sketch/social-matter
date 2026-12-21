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
