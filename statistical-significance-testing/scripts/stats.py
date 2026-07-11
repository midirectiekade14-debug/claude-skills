"""Stdlib-only statistics: chi-square survival function (even df) and Fisher's
combined-probability method.

No scipy/numpy dependency needed — closed-form survival function for even
degrees of freedom (Abramowitz & Stegun 26.4.19):

    chi2_sf(x, df=2k) = exp(-x/2) * sum_{i=0}^{k-1} (x/2)^i / i!

Usage: copy this file directly into your project. See ../SKILL.md building
block 4 for when and why you need this (above all: never multiply p-values
naively as a "combination" — use fisher_combined_p).
"""

from __future__ import annotations

import math


def chi2_sf(x: float, df: int) -> float:
    """Survival function P(X > x) for chi-squared with even df.

    Closed form (Abramowitz & Stegun 26.4.19), exact for df=2k.
    """
    if df <= 0 or df % 2 != 0:
        raise ValueError(f"df must be a positive even number, got {df}")
    if x < 0:
        raise ValueError(f"x must be >= 0, got {x}")
    k = df // 2
    half_x = x / 2.0
    total = 0.0
    term = 1.0  # (half_x)^0 / 0!
    for i in range(k):
        if i > 0:
            term *= half_x / i
        total += term
    return math.exp(-half_x) * total


def fisher_combined_p(p_values: list[float]) -> tuple[float, float]:
    """Fisher's method: combine k independent p-values.

    chi2 = -2 * sum(ln(p_i)), df = 2k, p_combined = chi2_sf(chi2, df).

    Returns (chi2, p_combined).

    Important: this is NOT the same as p1 * p2 * ... * pk (naive product).
    That naive product is statistically invalid and gives a far too
    optimistic (too low) number — see ../references/worked-example.md for
    a concrete case where this difference made the difference between a
    wrong and a correct conclusion.
    """
    if not p_values:
        raise ValueError("p_values must not be empty")
    for p in p_values:
        if not (0.0 < p <= 1.0):
            raise ValueError(f"each p-value must be in (0, 1], got {p}")
    chi2 = -2.0 * sum(math.log(p) for p in p_values)
    df = 2 * len(p_values)
    p_combined = chi2_sf(chi2, df)
    return chi2, p_combined


def resolution_floor(k: int) -> float:
    """Theoretical p-value lower bound for a battery with k independent
    binary tie-decisions: (1/2)^k.

    A per-tier criterion of p<=0.05 on a battery with k tie-decisions can
    never be met if resolution_floor(k) > 0.05 — regardless of how strong
    the real signal is. Calculate this BEFORE you preregister a criterion.
    See ../SKILL.md "Two pitfalls".
    """
    if k <= 0:
        raise ValueError(f"k must be a positive integer, got {k}")
    return 0.5**k
