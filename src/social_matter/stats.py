"""Paired differences and their bootstrap interval (PROJECT_PLAN.md, section 4.4)."""

from dataclasses import dataclass
from statistics import NormalDist

import numpy as np

RESAMPLES = 10_000


@dataclass(frozen=True)
class Interval:
    low: float
    high: float
    method: str  # "BCa", "percentile" (declared fallback) or "degenerate"


def bootstrap_mean(values, seed: int, resamples: int = RESAMPLES, level: float = 0.95) -> Interval:
    """Interval for the mean, resampling independent pairs with replacement."""
    x = np.asarray(values, dtype=float)
    n = len(x)
    if n < 2 or not np.isfinite(x).all():
        raise ValueError("need at least two finite values")
    if np.ptp(x) == 0:
        return Interval(x[0], x[0], "degenerate")
    rng = np.random.default_rng(seed)
    means = np.concatenate(
        [x[rng.integers(n, size=(500, n))].mean(axis=1) for _ in range(-(-resamples // 500))]
    )[:resamples]
    normal = NormalDist()
    tails = np.array([(1 - level) / 2, (1 + level) / 2])
    # Ties count one half, which matters for discrete outcomes.
    below = (np.sum(means < x.mean()) + np.sum(means == x.mean()) / 2) / resamples
    if 0 < below < 1:
        z0 = normal.inv_cdf(below)
        # For the mean, the jackknife acceleration has this closed form.
        d = x - x.mean()
        a = np.sum(d**3) / (6 * np.sum(d**2) ** 1.5)
        z = z0 + np.array([normal.inv_cdf(t) for t in tails])
        if (1 - a * z > 0).all():
            adjusted = [normal.cdf(v) for v in z0 + z / (1 - a * z)]
            return Interval(*np.quantile(means, adjusted), "BCa")
    return Interval(*np.quantile(means, tails), "percentile")
