# Buckles Plot for Irreducible Water Saturation in Python

Companion code for the Medium article
[Buckles Plot for Irreducible Water Saturation in Python](https://medium.com/@kyle-t-jones/buckles-plot-for-irreducible-water-saturation-in-python-fd8fdb3a2e06)
(published 2026-05-17). The post as published, with its code, is in [`article.md`](article.md).

## What the article shows

Bulk volume water (BVW = porosity x water saturation) is roughly constant for rock at
irreducible water saturation, so on a porosity-Sw crossplot those samples fall along one
hyperbola, `Sw = BVW / porosity`. The Buckles plot draws a family of constant-BVW hyperbolas
and overlays log samples:

- **Pay zone** samples cluster on one hyperbola (BVW about 0.04) and produce water-free.
- **Transition zone** samples scatter across several hyperbolas and produce some water.
- **Water zone** samples sit at high Sw and high BVW.

## Quick start

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --frozen
uv run python -m buckles_plot   # figures/ and output.log
uv run pytest -q
```

Options (defaults are the article's values): `--seed`, `--pay-bvw`, `--figures-dir`,
`--rottweiler-csv`, `--output-log`. Every setting, with its unit, lives in
`src/buckles_plot/config.py`.

## Results

`uv run python -m buckles_plot` prints, and saves to [`output.log`](output.log):

```
Synthetic log samples (article, seed 42)
  pay         n=120  BVW mean 0.0402  std 0.0047  range 0.0296-0.0544
  transition  n=80   BVW mean 0.0668  std 0.0230  range 0.0291-0.1152
  water       n=80   BVW mean 0.1326  std 0.0458  range 0.0560-0.2088
  figure: figures/buckles_plot_synthetic.png
Rottweiler Sandstone zones A-J (KGS PfEFFER)
  pay         n=5    BVW mean 0.0488  std 0.0068  range 0.0432-0.0616
  transition  n=1    BVW mean 0.0882  std 0.0000  range 0.0882-0.0882
  water       n=4    BVW mean 0.1591  std 0.0503  range 0.0950-0.2231
  pay zones: A, B, C, D, E
  transition zones: F
  water zones: G, H, I, J
  figure: figures/buckles_plot_rottweiler.png
```

The synthetic pay samples average BVW 0.0402 with a spread (std 0.0047) about a fifth of the
transition zone's, which is the clustering the article reads off the plot. The synthetic samples
and isolines equal the arrays built by the article's code fences (checked by
`tests/test_article_parity.py`).

![Buckles plot of the article's synthetic samples](figures/buckles_plot_synthetic.png)

The second figure applies the same plot to ten zones of a real teaching well; the five pay zones
sit near BVW 0.04 to 0.06.

![Buckles plot of the Rottweiler Sandstone zones](figures/buckles_plot_rottweiler.png)

## Article section to code

| Article section | Code |
|---|---|
| Bulk Volume Water | `analysis.compute_bvw`, `analysis.summarize_bvw` |
| Implementation (`buckles_isoline`, isoline family) | `analysis.compute_buckles_isoline`, `plotting.draw_bvw_isolines`, `config.IsolineConfig` |
| Populating the Plot (pay, transition, water samples) | `data.generate_synthetic_zones`, `config.SyntheticConfig`, `plotting.scatter_zones` |
| Reading the Plot | `cli.log_zone_summaries` (BVW mean and spread per zone) |
| All sections | `plotting.plot_buckles`, `cli.run` |

## Data

- Synthetic samples: seeded generator (seed 42) that draws in the same order as the article's
  `np.random` calls.
- [`data/rottweiler_sandstone.csv`](data/rottweiler_sandstone.csv): zones A-J of the Rottweiler
  Sandstone, Toto Rottweiler #1, from the Kansas Geological Survey PfEFFER teaching example
  ([Archie equations table](https://www.kgs.ku.edu/software/PfEFFER-java/HELP/PfEFFER/Pfeffer-theory2.html)).
  Sw is from Archie with a=1, m=1.8, n=2, Rw=0.10 ohm-m; porosity is in percent.

## Layout

```
article.md            the post as published
src/buckles_plot/     config.py, data.py, analysis.py, plotting.py, cli.py (python -m buckles_plot)
tests/                analysis, data, CLI, and parity with the article's code fences
figures/              written by the CLI
```

## Disclaimer

Educational/demo code only. Not financial, safety, or engineering advice. Verify results
independently before any production or operational use.

## License

MIT, see [LICENSE](LICENSE).
