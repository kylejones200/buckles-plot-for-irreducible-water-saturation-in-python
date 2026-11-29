"""Command line entry point: draw the article's Buckles plot and log BVW by zone."""

import argparse
import logging
import sys
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from buckles_plot.analysis import BvwSummary, summarize_bvw
from buckles_plot.config import (
    FIGURES_DIR,
    OUTPUT_LOG,
    REPO_ROOT,
    ROTTWEILER_CSV,
    ROTTWEILER_FIGURE,
    SYNTHETIC_FIGURE,
    BucklesConfig,
)
from buckles_plot.data import ZoneSamples, generate_synthetic_zones, read_rottweiler_zones
from buckles_plot.plotting import SYNTHETIC_LEGEND, plot_buckles

LOG_FORMAT = "%(message)s"  # bare report lines, no timestamps, so output.log is reproducible
BVW_DECIMALS = 4  # BVW is a fraction near 0.01 to 0.2; four decimals separate the zones
ROTTWEILER_TITLE = "Rottweiler Sandstone, Toto Rottweiler #1 (KGS PfEFFER)"

logger = logging.getLogger(__name__)


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command line options; every default is the article's value.

    Args:
        argv: Arguments to parse; ``sys.argv[1:]`` when None.

    Returns:
        Parsed options.
    """
    defaults = BucklesConfig()
    parser = argparse.ArgumentParser(prog="buckles_plot", description=__doc__)
    parser.add_argument(
        "--seed", type=int, default=defaults.synthetic.seed, help="Synthetic sample seed."
    )
    parser.add_argument(
        "--pay-bvw",
        type=float,
        default=defaults.synthetic.pay_bvw,
        help="BVW the synthetic pay samples cluster on, fraction.",
    )
    parser.add_argument(
        "--figures-dir", type=Path, default=FIGURES_DIR, help="Folder for the PNG figures."
    )
    parser.add_argument(
        "--rottweiler-csv",
        type=Path,
        default=ROTTWEILER_CSV,
        help="Real zone data (porosity percent, Sw fraction).",
    )
    parser.add_argument(
        "--output-log",
        type=Path,
        default=OUTPUT_LOG,
        help=f"File that receives a copy of every reported line (default: {OUTPUT_LOG.name}).",
    )
    return parser.parse_args(argv)


def build_config(args: argparse.Namespace) -> BucklesConfig:
    """Turn parsed options into a ``BucklesConfig``.

    Args:
        args: Output of ``parse_args``.

    Returns:
        Configuration with command line overrides applied.
    """
    defaults = BucklesConfig()
    synthetic = replace(defaults.synthetic, seed=args.seed, pay_bvw=args.pay_bvw)
    return replace(defaults, synthetic=synthetic)


def display_path(path: Path) -> Path:
    """Show a path relative to the repository root when it lies inside it.

    Args:
        path: Path to report.

    Returns:
        ``path`` relative to ``REPO_ROOT``, or unchanged when outside it.
    """
    resolved = path.resolve()
    return resolved.relative_to(REPO_ROOT) if resolved.is_relative_to(REPO_ROOT) else path


def format_summary(name: str, summary: BvwSummary) -> str:
    """Format one zone's BVW spread on one line.

    Args:
        name: Zone name.
        summary: BVW statistics for the zone.

    Returns:
        Line such as ``  pay         n=120  BVW mean 0.0400  std 0.0040  range 0.0300-0.0500``.
    """
    d = BVW_DECIMALS
    return (
        f"  {name:<11} n={summary.n_samples:<4} BVW mean {summary.mean:.{d}f}  "
        f"std {summary.std:.{d}f}  range {summary.minimum:.{d}f}-{summary.maximum:.{d}f}"
    )


def log_zone_summaries(zones: dict[str, ZoneSamples]) -> dict[str, BvwSummary]:
    """Log BVW statistics for every zone and return them.

    Args:
        zones: Samples keyed by zone name.

    Returns:
        BVW summary keyed by zone name.
    """
    summaries = {name: summarize_bvw(zone) for name, zone in zones.items()}
    for name, summary in summaries.items():
        logger.info("%s", format_summary(name, summary))
    return summaries


def run(args: argparse.Namespace) -> dict[str, dict[str, BvwSummary]]:
    """Draw both figures and log BVW by zone for each sample set.

    Args:
        args: Output of ``parse_args``.

    Returns:
        BVW summaries keyed by sample set (``synthetic``, ``rottweiler``), then zone.
    """
    config = build_config(args)
    synthetic = generate_synthetic_zones(config.synthetic)
    logger.info("Synthetic log samples (article, seed %d)", config.synthetic.seed)
    synthetic_summaries = log_zone_summaries(synthetic)
    figure = plot_buckles(
        synthetic,
        args.figures_dir / SYNTHETIC_FIGURE,
        config.isolines,
        config.plot,
        legend=SYNTHETIC_LEGEND,
    )
    logger.info("  figure: %s", display_path(figure))

    rottweiler = read_rottweiler_zones(args.rottweiler_csv)
    logger.info("Rottweiler Sandstone zones A-J (KGS PfEFFER)")
    rottweiler_summaries = log_zone_summaries(rottweiler)
    for name, zone in rottweiler.items():
        letters = ", ".join(zone.labels)
        logger.info("  %s zones: %s", name, letters)
    figure = plot_buckles(
        rottweiler,
        args.figures_dir / ROTTWEILER_FIGURE,
        config.isolines,
        config.plot,
        marker_size_pt2=config.plot.zone_marker_size_pt2,
        title=ROTTWEILER_TITLE,
    )
    logger.info("  figure: %s", display_path(figure))
    return {"synthetic": synthetic_summaries, "rottweiler": rottweiler_summaries}


def configure_logging(output_log: Path) -> logging.FileHandler:
    """Send report lines to stdout and to ``output_log`` (rewritten each run).

    Library warnings use the ``warnings`` module and go to stderr, so they stay
    out of the file.

    Args:
        output_log: File that receives a copy of every reported line.

    Returns:
        The file handler, for the caller to remove and close when the run ends.
    """
    output_log.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(output_log, mode="w", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logging.basicConfig(
        level=logging.INFO,
        format=LOG_FORMAT,
        handlers=[logging.StreamHandler(sys.stdout), file_handler],
    )
    root = logging.getLogger()
    if file_handler not in root.handlers:  # basicConfig is a no-op once root has handlers
        root.addHandler(file_handler)
    return file_handler


def main(argv: Sequence[str] | None = None) -> None:
    """Draw the Buckles plots and log BVW by zone.

    Args:
        argv: Arguments to parse; ``sys.argv[1:]`` when None.
    """
    args = parse_args(argv)
    file_handler = configure_logging(args.output_log)
    try:
        run(args)
    finally:
        logging.getLogger().removeHandler(file_handler)
        file_handler.close()


if __name__ == "__main__":
    main()
