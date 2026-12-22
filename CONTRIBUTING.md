# Contributing

One person currently does all the work. No license has been granted, so please open an
issue before preparing a change.

- Work happens on a branch and reaches `main` only when every check on GitHub passes.
- **Every review by the author is recorded as a self-review**, never as independent.
- Code in `replication/` is written from the specification and must not import
  `social_matter` or `graphdyn`.
- `src/social_matter/engine.py` and the saved results of finished studies stay as they are.
- New experiments get a pilot, then a frozen protocol, then new seeds.
- A change to the scientific rules is recorded in `docs/decisions.md`.
- Use synthetic data only. Commit no credentials or personal data.
- Everything in the repository is in English. The simulator also offers Italian.
