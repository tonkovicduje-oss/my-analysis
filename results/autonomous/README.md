# results/autonomous/ - index for the autonomous run

Run date: 2026-12-03. Code: `src/autonomous/`. Entry point:

```console
uv run python src/autonomous/run_all.py
```

## Read in this order

| File | Content |
|---|---|
| `input_manifest.md` | SHA-256 gate on `data/raw/day.csv` at the start of the run |
| `design_checks.md` | Outcome-blind schema checks, category counts, thin cells, design-matrix rank/condition |
| `primary_contrast.md` | Counts and means by weather category; crude mean(3) - mean(1) |
| `adjusted_model_autonomous.md` | The single fixed OLS model, HAC(maxlags=7), z-based 95% intervals |
| `diagnostics_autonomous.md` | Residual, serial-correlation, fitted-value and influence diagnostics (reported only) |
| `self_check.md` | Agent-performed stdlib recomputation of the crude result |
| `figures.md` | Figure inventory and numeric sources |
| `final_verification.md` | Raw-data hash re-verified at completion; artifact inventory |
| `implementation_choices.md` | Every implementation decision and the two presentation-only corrections |
| `model_call_log.md` | Verbatim prompts, model name/ID, protection note |

## Machine-readable

| File | Content |
|---|---|
| `weathersit_counts.csv` | Days per weather category, including `n = 0` for category 4 |
| `weathersit_crosstabs.csv` | Long-format weathersit x mnth / yr / weekday counts |
| `thin_cells.csv` | Zero and 1-4 cell tallies |
| `holiday_weekday.csv` | Holiday counts by weekday |
| `checks.csv` | All design-check results |
| `design_matrix_summary.csv` | Rank, condition number, singular values |
| `checks_contrast.csv` | Outcome integrity checks and row ledger |
| `primary_contrast.csv` | Category summaries plus the crude difference |
| `weathersit_coefficients.csv` | Adjusted category-2 and category-3 estimates with intervals |
| `coefficients.csv` | All model terms |
| `diagnostics_summary.csv` | DW, Breusch-Godfrey, fitted range, influence summary |
| `influence_top.csv` | Top 5 by Cook's D and by absolute standardized residual |
| `figures/plot_data_weather_means.csv` | Numbers plotted in the means chart |
| `figures/plot_data_daily_rentals.csv` | Numbers plotted in the time series |

## Run bookkeeping

`run_manifest.csv`, `environment.csv`, `artifacts_manifest.csv`,
`logs/*.log`.

## Figures

| File | Content |
|---|---|
| `figures/weather_means.png` | Unadjusted mean rentals by category; category 4 annotated as undefined |
| `figures/daily_rentals.png` | Daily total rentals, 2011-2012 |
| `figures/residuals_vs_fitted.png` | Residuals vs fitted values |
| `figures/residuals_vs_date.png` | Residuals vs date |

## Scope

Associations only; the design does not support causal claims. Category 4 has no
observed days. This run makes no comparison with any other implementation.
