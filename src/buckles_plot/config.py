"""Settings for the Buckles plot: paths, column names, and the article's parameter values.

Porosity (phi), water saturation (Sw), and bulk volume water (BVW = phi * Sw) are
fractions (dimensionless, 0 to 1) everywhere in this package.
"""

from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ROTTWEILER_CSV = REPO_ROOT / "data" / "rottweiler_sandstone.csv"  # KGS PfEFFER teaching well
FIGURES_DIR = REPO_ROOT / "figures"
SYNTHETIC_FIGURE = "buckles_plot_synthetic.png"  # the article's figure
ROTTWEILER_FIGURE = "buckles_plot_rottweiler.png"  # same layout on real zone data
OUTPUT_LOG = REPO_ROOT / "output.log"  # copy of every reported line, rewritten each run

# Column names in data/rottweiler_sandstone.csv.
ZONE_COLUMN = "zone"
POROSITY_PCT_COLUMN = "porosity_pct"  # porosity in percent
SW_COLUMN = "sw"  # water saturation, fraction
ZONE_TYPE_COLUMN = "zone_type"  # pay, transition or water

PERCENT_PER_FRACTION = 100.0  # porosity_pct / 100 -> fraction

# Zone labels, in the order the article generates and plots them.
PAY = "pay"
TRANSITION = "transition"
WATER = "water"
ZONE_ORDER = (PAY, TRANSITION, WATER)


@dataclass(frozen=True)
class IsolineConfig:
    """Constant-BVW hyperbolas drawn behind the data (article "Implementation" block)."""

    bvw_values: tuple[float, ...] = (0.02, 0.04, 0.06, 0.08, 0.10, 0.15, 0.20)
    """BVW of each isoline, fraction of bulk rock volume."""
    sw_min: float = 0.05
    """Lowest water saturation sampled along each isoline, fraction."""
    sw_max: float = 1.0
    """Highest water saturation sampled along each isoline, fraction."""
    n_points: int = 300
    """Number of Sw samples per isoline."""
    sw_floor: float = 0.001
    """Sw floor that keeps phi = BVW / Sw finite, fraction."""
    phi_cap: float = 0.40
    """Porosity at which the isoline is clipped, fraction."""
    phi_plot_max: float = 0.38
    """Only isoline points with porosity below this are drawn, fraction."""


@dataclass(frozen=True)
class ZoneSpec:
    """Uniform sampling box for one synthetic zone."""

    n_samples: int
    """Number of log samples in the zone."""
    phi_range: tuple[float, float]
    """Porosity drawn uniformly from this range, fraction."""
    sw_range: tuple[float, float] | None = None
    """Sw drawn uniformly from this range, fraction (None for the pay zone, which follows BVW)."""


@dataclass(frozen=True)
class SyntheticConfig:
    """Synthetic log samples (article "Populating the Plot" block)."""

    seed: int = 42
    """Seed for NumPy's legacy global generator, as ``np.random.seed`` in the article."""
    pay: ZoneSpec = field(default_factory=lambda: ZoneSpec(120, (0.10, 0.22)))
    """Pay sand at irreducible Sw."""
    pay_bvw: float = 0.04
    """BVW the pay samples cluster on, fraction."""
    pay_sw_noise_std: float = 0.03
    """Standard deviation of Gaussian noise added to pay-zone Sw, fraction."""
    pay_sw_clip: tuple[float, float] = (0.05, 0.60)
    """Pay-zone Sw is clipped to this range, fraction."""
    transition: ZoneSpec = field(default_factory=lambda: ZoneSpec(80, (0.06, 0.16), (0.45, 0.80)))
    """Transition zone, scattered across several BVW lines."""
    water: ZoneSpec = field(default_factory=lambda: ZoneSpec(80, (0.06, 0.22), (0.80, 1.00)))
    """Water zone, Sw near 1."""


@dataclass(frozen=True)
class PlotConfig:
    """Figure layout (article "Implementation" and "Populating the Plot" blocks)."""

    figsize_inches: tuple[float, float] = (8.0, 8.0)
    """Figure width and height, inches."""
    phi_axis_max: float = 0.35
    """Upper porosity axis limit, fraction."""
    sw_axis_max: float = 1.0
    """Upper Sw axis limit, fraction (the real-data figure widens it to fit Sw above 1)."""
    label_offset_phi: float = 0.002
    """Horizontal offset of each isoline label from its curve, porosity fraction."""
    marker_size_pt2: float = 15.0
    """Scatter marker area, points squared."""
    zone_marker_size_pt2: float = 60.0
    """Marker area for the ten real zones, points squared."""


@dataclass(frozen=True)
class BucklesConfig:
    """All settings for one CLI run; defaults are the article's values."""

    isolines: IsolineConfig = field(default_factory=IsolineConfig)
    synthetic: SyntheticConfig = field(default_factory=SyntheticConfig)
    plot: PlotConfig = field(default_factory=PlotConfig)
