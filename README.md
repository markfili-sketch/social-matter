# SOCIAL MATTER

How does the spread of a synthetic narrative change when relationships are
concentrated inside separate groups, with the number of people, contacts and
initial sharers held fixed?

This repository studies that question with explicit threshold rules on synthetic
networks. The model describes sharing only. It says nothing about belief, intent
or truth, and its results do not transfer to real populations by themselves.

- Full plan (Italian): [PROJECT_PLAN.md](PROJECT_PLAN.md)
- Working rules: [CONTRIBUTING.md](CONTRIBUTING.md)

## Result

With 800 matched pairs, raising the cross-group share of ties from 10% to 50%
increased the mean external reach by 3.1 percentage points (95% interval 0.5 to
5.7). **This does not generalize across our own variants:** the sign reverses with
fewer initial sharers, larger groups or a second way of building the networks.

![Paired differences](figures/main/differences.png)

This is an open teaching replication. It claims no novelty, and every review so far
is a self-review. Read the [paper draft](paper/paper.md), the
[beginner's guide](docs/guide.md) or the [review report](docs/review-report.md).

## Use

Requires Python 3.12 or later. Work in a virtual environment.

| Command | What it does | Underlying command |
|---|---|---|
| `make install` | Install locked dependencies | `python -m pip install -r requirements.lock && python -m pip install --no-deps -e .` |
| `make test` | Run the tests | `python -m pytest -q` |
| `make demo` | Print the four-node example | `python -m social_matter` |
| `make dashboard` | Open the interface | `streamlit run dashboard/app.py` |
| `make reproduce` | Repeat and compare the main results (about 3 minutes on 4 cores) | See `Makefile` |
| `make paper` | Rebuild tables, figures and paper from saved results | See `Makefile` |

## Layout

| Path | Content |
|---|---|
| `src/social_matter/` | Engine, network pairs, record checks, statistics, experiment runner |
| `replication/` | Second implementation, which never imports the engine |
| `configs/`, `schemas/` | Experiment settings and file formats |
| `results/`, `figures/` | Saved pilot and main results |
| `analysis/`, `paper/` | Analysis scripts and paper draft |
| `dashboard/` | Interactive interface |
| `docs/`, `literature/` | Specification, protocol, ethics, guide, decisions, sources |

## License

None chosen yet, so all rights are reserved.
