import numpy as np
import pytest

from social_matter.stats import bootstrap_mean


def test_close_to_normal_theory():
    x = np.random.default_rng(0).normal(0.1, 1, 400)
    ci = bootstrap_mean(x, 1)
    half = 1.96 * x.std(ddof=1) / 20
    assert ci.method == "BCa"
    assert ci.low == pytest.approx(x.mean() - half, abs=0.015)
    assert ci.high == pytest.approx(x.mean() + half, abs=0.015)


def test_seeded_and_shifted_toward_the_long_tail():
    x = np.random.default_rng(0).exponential(1, 60)
    ci = bootstrap_mean(x, 1)
    assert ci == bootstrap_mean(x, 1)
    assert ci.high - x.mean() > x.mean() - ci.low


def test_identical_values_are_flagged():
    assert bootstrap_mean([0.0] * 10, 1).method == "degenerate"
    with pytest.raises(ValueError):
        bootstrap_mean([0.0, float("nan")], 1)
