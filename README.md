# SOCIAL MATTER

How does the spread of a synthetic narrative change when relationships are
concentrated inside separate groups, with the number of people, contacts and
initial sharers held fixed?

This repository studies that question with explicit threshold rules on synthetic
networks. The model describes sharing only. It says nothing about belief, intent
or truth, and its results do not transfer to real populations by themselves.

- Full plan (Italian): [PROJECT_PLAN.md](PROJECT_PLAN.md)
- Working rules: [CONTRIBUTING.md](CONTRIBUTING.md)

## Status

The synchronous threshold simulator works and passes the control experiments
EXP-00, EXP-01 and EXP-02. See [docs/reproduction.md](docs/reproduction.md).
The main comparison (EXP-03) has not been run, so there is no scientific result.

## Use

Requires Python 3.12 or later. Work in a virtual environment.

| Command | Underlying Python command |
|---|---|
| `make install` | `python -m pip install -r requirements.lock && python -m pip install --no-deps -e .` |
| `make test` | `python -m pytest -q` |
| `make demo` | `python -m social_matter` |

## Layout

- `src/social_matter/`: simulation engine
- `replication/`: second implementation, which never imports the engine
- `tests/`: control experiments and cross-check
