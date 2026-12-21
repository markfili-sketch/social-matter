"""Analysis of paired binary outcomes (docs/protocol-v2.md)."""

from math import comb, sqrt

Z95 = 1.959963984540054


def binomial_two_sided(successes: int, n: int) -> float:
    """Exact two-sided p-value for a fair coin."""
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(min(successes, n - successes) + 1))
    return min(1.0, 2 * tail / 2**n)


def mcnemar(first, second) -> dict:
    """Compare two binary outcomes measured on the same sets.

    The p-value is the exact McNemar test. The interval for the difference in
    proportions, second minus first, is the Agresti-Min adjusted Wald interval,
    which adds 0.5 to each cell and stays usable without discordant sets.
    """
    pairs = list(zip(first, second, strict=True))
    n = len(pairs)
    gained = sum(bool(b) and not a for a, b in pairs)
    lost = sum(bool(a) and not b for a, b in pairs)
    centre = (gained - lost) / (n + 2)
    half = Z95 * sqrt(gained + lost + 1 - (gained - lost) ** 2 / (n + 2)) / (n + 2)
    return {
        "sets": n, "only_first": lost, "only_second": gained,
        "difference": (gained - lost) / n,
        "ci_low": max(-1.0, centre - half), "ci_high": min(1.0, centre + half),
        "p_value": binomial_two_sided(gained, gained + lost),
    }


def wilson(successes: int, n: int) -> tuple[float, float]:
    p, z2 = successes / n, Z95**2
    centre = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z95 * sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
    return centre - half, centre + half


def holm(p_values) -> list[float]:
    """Holm-adjusted p-values, in the original order."""
    order = sorted(range(len(p_values)), key=lambda i: p_values[i])
    adjusted, running = [0.0] * len(p_values), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(p_values) - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted
