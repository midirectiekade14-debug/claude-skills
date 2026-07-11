"""Unit tests for stats.py — chi2_sf and fisher_combined_p.

Run with: python -m pytest test_stats.py -v
(or pytest test_stats.py -v from this directory)

Verifies chi2_sf against published critical chi-squared values and against
scipy if it happens to be installed (skips cleanly if scipy is missing —
this file introduces NO new dependency).
"""

from __future__ import annotations

import math

import pytest

from stats import chi2_sf, fisher_combined_p, resolution_floor


def test_chi2_sf_df2_matches_exponential():
    # For df=2, chi2_sf is exactly the exponential survival function: exp(-x/2).
    for x in (0.0, 1.0, 2.0, 5.0, 10.0):
        assert chi2_sf(x, 2) == pytest.approx(math.exp(-x / 2.0), rel=1e-12)


@pytest.mark.parametrize(
    "p_target,critical_value",
    [
        (0.10, 10.645),
        (0.05, 12.592),
        (0.01, 16.812),
    ],
)
def test_chi2_sf_df6_matches_published_critical_values(p_target, critical_value):
    # Published critical values for chi-squared with df=6.
    assert chi2_sf(critical_value, 6) == pytest.approx(p_target, abs=5e-4)


def test_chi2_sf_x_zero_is_one():
    assert chi2_sf(0.0, 4) == pytest.approx(1.0, rel=1e-12)


def test_chi2_sf_rejects_odd_df():
    with pytest.raises(ValueError):
        chi2_sf(1.0, 3)


def test_chi2_sf_rejects_nonpositive_df():
    with pytest.raises(ValueError):
        chi2_sf(1.0, 0)


def test_chi2_sf_rejects_negative_x():
    with pytest.raises(ValueError):
        chi2_sf(-1.0, 2)


def test_fisher_combined_p_rejects_empty_list():
    with pytest.raises(ValueError):
        fisher_combined_p([])


@pytest.mark.parametrize("bad_p", [0.0, -0.1, 1.1])
def test_fisher_combined_p_rejects_out_of_range(bad_p):
    with pytest.raises(ValueError):
        fisher_combined_p([0.5, bad_p])


def test_fisher_combined_p_worked_example():
    # Regression pin on a concrete, documented case — see
    # ../references/worked-example.md for the full story. These three
    # p-values combine to chi2~=12.949, p_combined~=0.0439 (calculated
    # post-hoc; prospectively confirmed on fresh seeds as p_combined~=0.0488).
    chi2, p_combined = fisher_combined_p([0.126, 0.102, 0.120])
    assert chi2 == pytest.approx(12.949, abs=1e-2)
    assert p_combined == pytest.approx(0.0439, abs=5e-4)


def test_fisher_combined_p_single_value_matches_input():
    # With k=1, the combination must reduce to the survival function itself.
    chi2, p_combined = fisher_combined_p([0.05])
    expected_chi2 = -2.0 * math.log(0.05)
    assert chi2 == pytest.approx(expected_chi2, rel=1e-12)
    assert p_combined == pytest.approx(0.05, abs=1e-9)


def test_fisher_combined_p_scipy_cross_check():
    scipy_stats = pytest.importorskip("scipy.stats")
    p_values = [0.126, 0.102, 0.120]
    chi2, p_combined = fisher_combined_p(p_values)
    scipy_chi2, scipy_p = scipy_stats.combine_pvalues(p_values, method="fisher")
    assert chi2 == pytest.approx(scipy_chi2, rel=1e-9)
    assert p_combined == pytest.approx(scipy_p, rel=1e-6)


def test_resolution_floor_matches_naive_power():
    assert resolution_floor(3) == pytest.approx(0.125, rel=1e-12)
    assert resolution_floor(1) == pytest.approx(0.5, rel=1e-12)


def test_resolution_floor_rejects_nonpositive_k():
    with pytest.raises(ValueError):
        resolution_floor(0)
