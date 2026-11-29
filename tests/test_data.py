"""Synthetic zones and the bundled Rottweiler Sandstone table."""

import numpy as np

from buckles_plot.config import PAY, TRANSITION, WATER, SyntheticConfig
from buckles_plot.data import generate_synthetic_zones, read_rottweiler_zones


def test_synthetic_zones_respect_sampling_boxes():
    config = SyntheticConfig()
    zones = generate_synthetic_zones(config)
    assert [len(zones[z].phi) for z in (PAY, TRANSITION, WATER)] == [120, 80, 80]
    pay = zones[PAY]
    assert pay.phi.min() >= 0.10 and pay.phi.max() <= 0.22
    assert pay.sw.min() >= 0.05 and pay.sw.max() <= 0.60
    assert zones[WATER].sw.min() >= 0.80


def test_synthetic_zones_change_with_seed():
    a = generate_synthetic_zones(SyntheticConfig(seed=1))[PAY].phi
    b = generate_synthetic_zones(SyntheticConfig(seed=2))[PAY].phi
    assert not np.array_equal(a, b)


def test_rottweiler_zones_group_by_type(tmp_path):
    csv_path = tmp_path / "zones.csv"
    csv_path.write_text(
        "# provenance line\n"
        "zone,rt_ohm_m,porosity_pct,sw,sh,zone_type\n"
        "A,39,24,0.18,0.82,pay\n"
        "G,2,19,1.00,0.00,water\n"
        "B,31,10,0.45,0.55,pay\n",
        encoding="utf-8",
    )
    zones = read_rottweiler_zones(csv_path)
    assert list(zones) == ["pay", "water"]
    assert zones["pay"].labels == ("A", "B")
    np.testing.assert_allclose(zones["pay"].phi, [0.24, 0.10])
    np.testing.assert_allclose(zones["water"].sw, [1.00])


def test_bundled_rottweiler_file_has_ten_zones():
    zones = read_rottweiler_zones()
    assert sum(len(z.labels) for z in zones.values()) == 10
    assert zones["pay"].labels == ("A", "B", "C", "D", "E")
