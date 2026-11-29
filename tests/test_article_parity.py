"""The package reproduces the arrays the article's code fences build."""

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pytest

from buckles_plot.analysis import compute_buckles_isoline
from buckles_plot.config import PAY, TRANSITION, WATER, BucklesConfig
from buckles_plot.data import generate_synthetic_zones

ARTICLE = Path(__file__).resolve().parents[1] / "article.md"


@pytest.fixture(scope="module")
def article_namespace() -> dict:
    """Run every Python fence of article.md, in order, in one namespace."""
    fences = re.findall(r"```python\n(.*?)```", ARTICLE.read_text(encoding="utf-8"), re.S)
    assert len(fences) == 2  # "Implementation" and "Populating the Plot"
    namespace: dict = {}
    for fence in fences:
        exec(compile(fence, str(ARTICLE), "exec"), namespace)
    plt.close("all")
    return namespace


def test_synthetic_zones_equal_article_arrays(article_namespace):
    zones = generate_synthetic_zones(BucklesConfig().synthetic)
    for zone, prefix in ((PAY, "pay"), (TRANSITION, "trans"), (WATER, "water")):
        np.testing.assert_array_equal(zones[zone].phi, article_namespace[f"phi_{prefix}"])
        np.testing.assert_array_equal(zones[zone].sw, article_namespace[f"sw_{prefix}"])


def test_isolines_equal_article_function(article_namespace):
    config = BucklesConfig().isolines
    sw = article_namespace["sw_range"]
    assert tuple(article_namespace["bvw_values"]) == config.bvw_values
    for bvw in config.bvw_values:
        np.testing.assert_array_equal(
            compute_buckles_isoline(sw, bvw, config),
            article_namespace["buckles_isoline"](sw, bvw),
        )
