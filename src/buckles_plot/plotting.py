"""Buckles crossplot: porosity on x, water saturation on y, constant-BVW hyperbolas behind."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from buckles_plot.analysis import compute_buckles_isoline
from buckles_plot.config import PAY, TRANSITION, WATER, IsolineConfig, PlotConfig
from buckles_plot.data import ZoneSamples

STYLE_PATH = Path(__file__).with_name("article.mplstyle")

# Isoline and marker styling from the article's code.
ISOLINE_STYLE = {"color": "black", "linestyle": "-", "linewidth": 0.8, "alpha": 0.5}
ISOLINE_LABEL_FONT_PT = 7
ZONE_MARKERS = {PAY: "o", TRANSITION: "s", WATER: "^"}
SYNTHETIC_LEGEND = {PAY: "Pay zone", TRANSITION: "Transition", WATER: "Water zone"}
ZONE_LETTER_OFFSET_PT = (4, 4)  # zone letter offset from its marker, points
SW_HEADROOM = 0.05  # extra Sw axis above the largest real sample, fraction
SCATTER_ZORDER = 5  # markers above the isolines


def draw_bvw_isolines(ax: plt.Axes, config: IsolineConfig, label_offset_phi: float) -> None:
    """Draw one labelled constant-BVW hyperbola per configured BVW.

    Args:
        ax: Axes with porosity on x and Sw on y.
        config: Isoline BVW values, Sw sampling and porosity limits.
        label_offset_phi: Horizontal gap between a curve and its label, porosity fraction.
    """
    sw = np.linspace(config.sw_min, config.sw_max, config.n_points)
    for bvw in config.bvw_values:
        phi = compute_buckles_isoline(sw, bvw, config)
        mask = phi < config.phi_plot_max
        ax.plot(phi[mask], sw[mask], **ISOLINE_STYLE)
        mid = len(phi[mask]) // 2
        ax.text(
            phi[mask][mid] + label_offset_phi,
            sw[mask][mid],
            f"BVW={bvw:.2f}",
            fontsize=ISOLINE_LABEL_FONT_PT,
        )


def scatter_zones(
    ax: plt.Axes, zones: dict[str, ZoneSamples], legend: dict[str, str], size_pt2: float
) -> None:
    """Scatter each zone with its own marker and annotate any zone labels.

    Args:
        ax: Axes with porosity on x and Sw on y.
        zones: Samples keyed by zone name.
        legend: Legend text keyed by zone name.
        size_pt2: Marker area, points squared.
    """
    for name, zone in zones.items():
        ax.scatter(
            zone.phi,
            zone.sw,
            s=size_pt2,
            marker=ZONE_MARKERS[name],
            label=legend[name],
            zorder=SCATTER_ZORDER,
        )
        if not zone.labels:  # synthetic samples carry no zone letters
            continue
        for label, phi, sw in zip(zone.labels, zone.phi, zone.sw, strict=True):
            ax.annotate(label, (phi, sw), xytext=ZONE_LETTER_OFFSET_PT, textcoords="offset points")


def plot_buckles(
    zones: dict[str, ZoneSamples],
    out_path: Path,
    isolines: IsolineConfig,
    plot: PlotConfig,
    *,
    legend: dict[str, str] | None = None,
    marker_size_pt2: float | None = None,
    title: str | None = None,
) -> Path:
    """Draw a Buckles plot and save it.

    Args:
        zones: Samples keyed by zone name.
        out_path: PNG file to write; its folder is created when missing.
        isolines: Constant-BVW hyperbolas to draw.
        plot: Figure size, axis limits and label offset.
        legend: Legend text keyed by zone name; the zone name, capitalised, when None.
        marker_size_pt2: Marker area, points squared; ``plot.marker_size_pt2`` when None.
        title: Optional axes title.

    Returns:
        ``out_path``.
    """
    plt.style.use(STYLE_PATH)
    legend = legend or {name: name.capitalize() for name in zones}
    size = plot.marker_size_pt2 if marker_size_pt2 is None else marker_size_pt2
    fig, ax = plt.subplots(figsize=plot.figsize_inches)
    draw_bvw_isolines(ax, isolines, plot.label_offset_phi)
    scatter_zones(ax, zones, legend, size)
    largest_sw = max(float(zone.sw.max()) for zone in zones.values())
    sw_top = plot.sw_axis_max if largest_sw <= plot.sw_axis_max else largest_sw + SW_HEADROOM
    ax.set_xlabel("Porosity (fraction)")
    ax.set_ylabel("Water Saturation (fraction)")
    ax.set_xlim(0, plot.phi_axis_max)
    ax.set_ylim(0, sw_top)
    ax.legend(loc="upper right")
    if title:
        ax.set_title(title)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path)
    plt.close(fig)
    return out_path
