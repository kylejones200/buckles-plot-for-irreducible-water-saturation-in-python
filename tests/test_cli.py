"""Command line entry point."""

import logging
from pathlib import Path

import pytest

from buckles_plot.cli import build_config, main, parse_args


def run_cli(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> tuple[Path, Path]:
    """Run the CLI into tmp_path so the committed output.log and figures stay untouched."""
    caplog.set_level(logging.INFO)
    output_log = tmp_path / "logs" / "output.log"
    figures = tmp_path / "figures"
    main(["--output-log", str(output_log), "--figures-dir", str(figures)])
    return output_log, figures


def test_cli_writes_both_figures(tmp_path, caplog):
    _, figures = run_cli(tmp_path, caplog)
    for name in ("buckles_plot_synthetic.png", "buckles_plot_rottweiler.png"):
        assert (figures / name).stat().st_size > 0


def test_cli_reports_pay_cluster_on_article_bvw(tmp_path, caplog):
    run_cli(tmp_path, caplog)
    messages = [record.getMessage() for record in caplog.records]
    assert "Synthetic log samples (article, seed 42)" in messages
    pay_line = next(m for m in messages if m.strip().startswith("pay ") and "n=120" in m)
    # Article: pay points "cluster on BVW = 0.04".
    assert "BVW mean 0.0402" in pay_line
    assert "  pay zones: A, B, C, D, E" in messages


def test_output_log_holds_every_reported_line(tmp_path, caplog):
    output_log, _ = run_cli(tmp_path, caplog)
    text = output_log.read_text(encoding="utf-8")
    assert text == "".join(f"{record.getMessage()}\n" for record in caplog.records)


def test_cli_overrides_reach_config():
    config = build_config(parse_args(["--seed", "7", "--pay-bvw", "0.06"]))
    assert config.synthetic.seed == 7
    assert config.synthetic.pay_bvw == 0.06
