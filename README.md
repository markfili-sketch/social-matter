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

**A message needing confirmation travels best at an intermediate share of ties between
groups.** With too few, it stops at the border of its group. With too many, it fails to
start. The best share depends on the threshold and the number of starters.

![Cascades by share of cross-group ties](figures/v2-main/sweep.png)

This comes from 2,000 matched sets of networks and 200,000 runs, under a
[protocol](docs/protocol-v2.md) frozen beforehand, with exact paired tests adjusted for
multiple comparisons. The first study compared only 10% and 50% and found a small
difference whose sign was unstable. The second study points to a reason: those two shares lie on opposite sides of the peak.

This is an open teaching replication. The effect was already known and we claim no
novelty. Every review so far is a self-review. Read the [paper draft](paper/paper.md),
the [beginner's guide](docs/guide.md) or the [review report](docs/review-report.md).

## Simulator

Open [simulator/index.html](simulator/index.html) in a browser. Nothing to install. Change
the networks, the rule and the starters, watch the spread step by step, and repeat it
hundreds of times. English and Italian.

## Use

Requires Python 3.12 or later. Work in a virtual environment.

| Command | What it does | Underlying command |
|---|---|---|
| `make install` | Install locked dependencies | `python -m pip install -r requirements.lock && python -m pip install --no-deps -e .` |
| `make test` | Run the tests | `python -m pytest -q` |
| `make demo` | Print the four-node example | `python -m social_matter` |
| `make dashboard` | Open the interface | `streamlit run dashboard/app.py` |
| `make reproduce` | Repeat and compare the main results (about 3 minutes on 4 cores) | See `Makefile` |
| `make v2` | Repeat and compare the 200,000 runs of version 2 (about 10 minutes on 4 cores) | See `Makefile` |
| `make v2-check` | Same, for the first 200 sets (about 1 minute) | See `Makefile` |
| `make paper` | Rebuild tables, figures and paper from saved results | See `Makefile` |

## Layout

| Path | Content |
|---|---|
| `src/social_matter/` | Engine, network pairs, record checks, statistics, experiment runner |
| `replication/` | Second implementation, which never imports the engine |
| `configs/`, `schemas/` | Experiment settings and file formats |
| `results/`, `figures/` | Saved pilot and main results of both versions |
| `analysis/`, `paper/` | Analysis scripts and paper draft |
| `simulator/` | Browser simulator and its engine |
| `dashboard/` | Interface to the saved results of version 1 |
| `docs/`, `literature/` | Specification, protocol, ethics, guide, decisions, sources |

## License

None chosen yet, so all rights are reserved.
