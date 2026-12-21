"""Analysis of paired binary outcomes (docs/protocol-v2.md)."""

from collections.abc import Iterable
from decimal import Context, Decimal
from fractions import Fraction
from math import comb, sqrt

Z95 = 1.959963984540054


def binomial_exact(successes: int, n: int) -> Fraction:
    """Exact two-sided p-value for a fair coin, without rounding."""
    tail = sum(comb(n, i) for i in range(min(successes, n - successes) + 1))
    return min(Fraction(1), Fraction(2 * tail, 2**n))


def binomial_two_sided(successes: int, n: int) -> float:
    """The same as a float. Values below about 1e-308 become zero."""
    return float(binomial_exact(successes, n))


def scientific(value: Fraction, digits: int = 6) -> str:
    """Text such as 2.05861E-467. Floats cannot hold numbers this small."""
    context = Context(prec=digits, Emin=-10**9, Emax=10**9)
    return f"{context.divide(Decimal(value.numerator), Decimal(value.denominator)):.{digits - 1}E}"


def sign_flip_exact(values: Iterable[int]) -> Fraction:
    """Exact two-sided p-value for whole numbers whose signs are fair coins under the null.

    Adds up the chance of every total at least as far from zero as the observed one.
    """
    values = [int(v) for v in values]
    ways = 1  # bit field: ways holds, for each total, how many sign choices give it
    sizes = [abs(v) for v in values if v]
    width, reach = len(sizes) + 1, sum(sizes)
    for size in sizes:  # totals are shifted so that all signs minus gives position 0
        ways += ways << (2 * size * width)
    seen, mask, count = abs(sum(values)), (1 << width) - 1, 0
    for position in range(0, 2 * reach + 1):
        if abs(position - reach) >= seen:
            count += (ways >> (position * width)) & mask
    return Fraction(count, 2 ** len(sizes))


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


def holm(p_values) -> list:
    """Holm-adjusted p-values, in the original order. Fractions stay exact."""
    order = sorted(range(len(p_values)), key=lambda i: p_values[i])
    adjusted, running = [0] * len(p_values), 0
    for rank, i in enumerate(order):
        running = max(running, min(1, (len(p_values) - rank) * p_values[i]))
        adjusted[i] = running
    return adjusted
