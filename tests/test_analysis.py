"""Bulk volume water and isoline arithmetic."""

import numpy as np
import pytest

from buckles_plot.analysis import compute_buckles_isoline, compute_bvw, summarize_bvw
from buckles_plot.config import IsolineConfig
from buckles_plot.data import ZoneSamples


def test_bvw_is_porosity_times_saturation():
    # Article: 10% porosity at Sw 0.40 has the same BVW as 20% porosity at Sw 0.20.
    bvw = compute_bvw(np.array([0.10, 0.20]), np.array([0.40, 0.20]))
    np.testing.assert_allclose(bvw, [0.04, 0.04])


def test_isoline_follows_hyperbola_and_is_clipped():
    config = IsolineConfig()
    sw = np.array([0.0, 0.05, 0.2, 1.0])
    phi = compute_buckles_isoline(sw, 0.04, config)
    # Sw 0 uses the 0.001 floor (phi 40 -> capped at 0.40); 0.04/0.05 = 0.8 is also capped.
    np.testing.assert_allclose(phi, [0.40, 0.40, 0.20, 0.04])


def test_summary_of_points_on_one_hyperbola_has_zero_spread():
    phi = np.array([0.10, 0.16, 0.20])
    summary = summarize_bvw(ZoneSamples(phi, 0.05 / phi))
    assert summary.n_samples == 3
    assert summary.mean == pytest.approx(0.05)
    assert summary.std == pytest.approx(0.0, abs=1e-12)
