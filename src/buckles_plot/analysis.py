"""Bulk volume water and constant-BVW isolines (article "Bulk Volume Water" section)."""

from dataclasses import dataclass

import numpy as np

from buckles_plot.config import IsolineConfig
from buckles_plot.data import ZoneSamples


@dataclass(frozen=True)
class BvwSummary:
    """Spread of BVW within one zone, all fractions of bulk rock volume."""

    n_samples: int
    mean: float
    std: float
    minimum: float
    maximum: float


def compute_bvw(phi: np.ndarray, sw: np.ndarray) -> np.ndarray:
    """Bulk volume water, the fraction of rock volume occupied by water.

    Args:
        phi: Porosity, fraction.
        sw: Water saturation, fraction.

    Returns:
        ``phi * sw``, fraction.
    """
    return phi * sw


def compute_buckles_isoline(sw: np.ndarray, bvw: float, config: IsolineConfig) -> np.ndarray:
    """Porosity along a constant-BVW hyperbola, ``phi = BVW / Sw``.

    Args:
        sw: Water saturation, fraction.
        bvw: Bulk volume water of the isoline, fraction.
        config: Sw floor and porosity cap.

    Returns:
        Porosity at each Sw, clipped to ``[0, config.phi_cap]``.
    """
    phi = bvw / np.maximum(sw, config.sw_floor)
    return np.clip(phi, 0.0, config.phi_cap)


def summarize_bvw(zone: ZoneSamples) -> BvwSummary:
    """Describe how tightly a zone's samples follow one BVW hyperbola.

    Args:
        zone: Porosity and Sw samples.

    Returns:
        Count, mean, standard deviation (population) and range of BVW.
    """
    bvw = compute_bvw(zone.phi, zone.sw)
    return BvwSummary(
        n_samples=int(bvw.size),
        mean=float(bvw.mean()),
        std=float(bvw.std()),
        minimum=float(bvw.min()),
        maximum=float(bvw.max()),
    )
