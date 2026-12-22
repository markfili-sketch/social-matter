<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
    <img alt="K₀ Lab" src="assets/logo/logo-light.svg" width="300">
  </picture>
</p>

# SOCIAL MATTER

*A project of [K₀ Lab](https://k0lab.com), a small personal laboratory for mathematics and simulation.*

How does the spread of a synthetic narrative change when relationships are
concentrated inside separate groups, with the number of people, contacts and
initial sharers held fixed?

This repository studies that question with explicit threshold rules on synthetic
networks. The model describes sharing only. It says nothing about belief, intent
or truth, and its results do not transfer to real populations by themselves.

- Question and limits: [docs/charter.md](docs/charter.md)
- State of every task: [docs/evidence.md](docs/evidence.md)
- Working rules: [CONTRIBUTING.md](CONTRIBUTING.md)

## Result

**When two confirmations are needed, a message can spread more with an intermediate share of
ties between groups.** In our synthetic networks with three starters, a cascade happens in
15.4% of runs at 5% cross-group ties, 71.65% at 20% and 18.5% at 70%. With ten starters,
every run from 20% to 70% cascades. The rule measures who shares, not what a person believes.

![Cascades by share of cross-group ties](figures/v2-main/sweep.png)

This is [study 2](docs/protocol-v2.md): 2,000 matched sets, 24,000 networks and 200,000 runs.
Of these, 8,000 runs repeat earlier conditions on purpose and are not new evidence.

**The best share is not a constant. It also depends on who is tied to whom *inside* each
group.** In [study 3](docs/protocol-v3.md), 3,000 new sets, we kept every tie between groups and replaced
80% of those inside. The better of 10% and 20% switched from 20% to 10%.

![Cascades and the two steps behind them](figures/v3-main/curves.png)

A cascade answers two questions at once: does the message **fill its first group**, and
does a full group **reach the others**? Ties inside groups act mostly on the first. With unequal groups the effect remains, but 20% stays ahead.

Each protocol was frozen before its main runs, with exact paired tests adjusted for
multiple comparisons. [Study 1](docs/protocol.md) compared only 10% and 50% and found a small difference
whose sign was unstable, because those shares lie on opposite sides of the peak.

**Checked with software and data made by others.** In [study 4](docs/external-report.md) two
independent programs, CyNetDiff and NDlib, agreed with ours in every run. The peak also
appears in simulations on the real ties of 36 Korean and Brazilian villages. **What people in
those villages really adopted does not show it.** It remains a result about a model.

**Laws do not show the two-contact rule either.** In [study 6](docs/states-report.md), 667 policies
adopted by the US states, one bordering state that has adopted already matters, and the second
adds about as much as the first. (Number 5 is kept for a planned study.)

This is an open teaching replication. The optimum was already known and we claim no
novelty. **Nobody outside the project has reviewed it or tested the guide.** Every review is a
self-review. Read the [paper](paper/paper.md) ([PDF](paper/paper.pdf)),
the [beginner's guide](docs/guide.md) or the [review report](docs/review-report.md).

## Simulator

Download the repository (green **Code** button, then **Download ZIP**), unpack it and open
`simulator/index.html` in a browser. Keep `engine.js` in the same folder. Nothing to install. Choose
how a message passes on, change the networks and the people, watch it step by step, and
repeat it hundreds of times. The page is in English, with a button for Italian.

| Rule | What it asks |
|---|---|
| Threshold | How many different contacts must confirm a message? |
| Reversible | What if people stop when too few contacts still repeat it? |
| Chance | What if one contact can be enough? |
| Competing | Can a correction catch up with a message? |

For larger or repeatable work, describe the same settings in a
[scenario file](docs/engine.md#scenario-files) and run it:

```sh
social-matter run scenarios/correction-delay.toml
```

The [first scenarios](docs/scenarios.md) are exploratory. The
[engine](docs/engine.md) is general and separate from the social part.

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
| `make v3` | Repeat and compare the 186,000 runs of study 3 (about 15 minutes on 4 cores) | See `Makefile` |
| `make v3-check` | Same, for the first 100 sets (about 1 minute) | See `Makefile` |
| `make outside` | Install outside software, download the village data and repeat study 4 (about 10 minutes on 4 cores) | See `Makefile` |
| `make states` | Download the records of the US states and repeat study 6 (about 2 minutes) | See `Makefile` |
| `make browser` | Try the simulator in a real browser (needs Node and Playwright) | See `Makefile` |
| `make scenarios` | Run the four example scenarios (about 20 seconds on 4 cores) | See `Makefile` |
| `make paper` | Rebuild tables, figures and paper from saved results | See `Makefile` |
| `make pdf` | Rebuild the PDF of the paper (needs pandoc, Node and Playwright) | See `Makefile` |

## Layout

| Path | Content |
|---|---|
| `replication/` | Second implementation, which never imports the engine |
| `external/` | Studies 4 and 6: software and data made by others |
| `configs/`, `schemas/` | Experiment settings and file formats |
| `results/`, `figures/` | Saved pilot and main results of the studies |
| `analysis/`, `paper/` | Analysis scripts and paper draft |
| `src/graphdyn/` | General engine, scenario files and command line |
| `src/social_matter/` | Social networks, and the engine of studies 1 and 2 |
| `scenarios/` | Example scenario files |
| `simulator/` | Browser simulator and its engine |
| `dashboard/` | Interface to the saved results of version 1 |
| `docs/`, `literature/` | Specification, protocol, ethics, guide, decisions, sources |

## License

None chosen yet, so all rights are reserved.
