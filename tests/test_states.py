import numpy as np
import pytest

pytest.importorskip("pandas")
from external import states  # noqa: E402
from replication.recompute_v6 import odds_ratios  # noqa: E402


def test_map():
    assert len(states.STATES) == 48 and len(states.borders()) == 105
    assert (states.MAP == states.MAP.T).all() and not states.MAP.diagonal().any()
    assert states.DEGREE[states.PLACE["Maine"]] == 1
    assert states.DEGREE[states.PLACE["Tennessee"]] == states.DEGREE.max() == 8


def test_two_programs_agree_on_invented_records():
    years = states.invented("simple", np.random.default_rng(5), policies=30)
    near = {s: {states.STATES[j] for j in np.flatnonzero(states.MAP[i])}
            for i, s in enumerate(states.STATES)}
    adoption = {p: {s: int(row[i]) for i, s in enumerate(states.STATES) if np.isfinite(row[i])}
                for p, row in enumerate(years)}
    other = odds_ratios(adoption, near)
    terms = states.Records(years).terms()
    for name in states.STEPS:
        assert np.exp(states.log_ratio(terms[name])) == pytest.approx(other[name])


def test_moving_the_map_is_the_same_as_moving_the_records():
    rng = np.random.default_rng(6)
    years = states.invented("threshold", rng, policies=20)
    order = states.shuffled(states.CLASS, rng)
    moved = np.empty_like(years)
    moved[:, order] = years  # state i now sits at place order[i]
    keep = states.Records(years)
    near = states.MAP[np.ix_(order, order)] @ keep.before
    assert (near == (states.MAP @ states.Records(moved).before)[order]).all()


def test_shuffle_stays_inside_groups():
    groups = states.REGION_OF * 2 + states.CLASS
    order = states.shuffled(groups, np.random.default_rng(7))
    assert (groups[order] == groups).all() and sorted(order) == list(range(48))
