"""Sample sets for the Buckles plot: the article's synthetic zones and a real teaching well."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from buckles_plot.config import (
    PAY,
    PERCENT_PER_FRACTION,
    POROSITY_PCT_COLUMN,
    ROTTWEILER_CSV,
    SW_COLUMN,
    TRANSITION,
    WATER,
    ZONE_COLUMN,
    ZONE_TYPE_COLUMN,
    SyntheticConfig,
)

COMMENT_PREFIX = "#"  # provenance lines at the top of the bundled CSV


@dataclass(frozen=True)
class ZoneSamples:
    """Porosity and water saturation for one zone, both fractions."""

    phi: np.ndarray
    sw: np.ndarray
    labels: tuple[str, ...] = ()


def generate_synthetic_zones(config: SyntheticConfig) -> dict[str, ZoneSamples]:
    """Draw the article's pay, transition and water samples.

    Draws happen in the article's order from a legacy ``RandomState`` seeded like
    ``np.random.seed``, so the samples equal the article's arrays exactly.

    Args:
        config: Sample counts, ranges and seed.

    Returns:
        Samples keyed by zone name (``pay``, ``transition``, ``water``).
    """
    rng = np.random.RandomState(config.seed)
    pay_phi = rng.uniform(*config.pay.phi_range, config.pay.n_samples)
    pay_noise = rng.normal(0, config.pay_sw_noise_std, config.pay.n_samples)
    pay_sw = np.clip(config.pay_bvw / pay_phi + pay_noise, *config.pay_sw_clip)
    zones = {PAY: ZoneSamples(pay_phi, pay_sw)}
    for name, spec in ((TRANSITION, config.transition), (WATER, config.water)):
        phi = rng.uniform(*spec.phi_range, spec.n_samples)
        sw = rng.uniform(*spec.sw_range, spec.n_samples)
        zones[name] = ZoneSamples(phi, sw)
    return zones


def read_rottweiler_zones(csv_path: Path = ROTTWEILER_CSV) -> dict[str, ZoneSamples]:
    """Read the Rottweiler Sandstone zones (KGS PfEFFER) grouped by zone type.

    Args:
        csv_path: Bundled CSV with porosity in percent and Archie Sw as a fraction.

    Returns:
        Samples keyed by zone type, each carrying its zone letters as labels.
    """
    with csv_path.open(newline="", encoding="utf-8") as handle:
        lines = [line for line in handle if not line.lstrip().startswith(COMMENT_PREFIX)]
    rows = list(csv.DictReader(lines))
    zones: dict[str, ZoneSamples] = {}
    for zone_type in dict.fromkeys(row[ZONE_TYPE_COLUMN] for row in rows):
        members = [row for row in rows if row[ZONE_TYPE_COLUMN] == zone_type]
        zones[zone_type] = ZoneSamples(
            phi=np.array([float(r[POROSITY_PCT_COLUMN]) / PERCENT_PER_FRACTION for r in members]),
            sw=np.array([float(r[SW_COLUMN]) for r in members]),
            labels=tuple(r[ZONE_COLUMN] for r in members),
        )
    return zones
