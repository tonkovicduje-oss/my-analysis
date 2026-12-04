# Figures - autonomous run

Produced by `src/autonomous/06_plots.py` at 2026-12-03T15:53:57Z.

| File | Content | Numeric source |
|---|---|---|
| `figures/weather_means.png` | Unadjusted mean daily rentals by weather category; category 4 shown as n = 0 with an undefined mean | `figures/plot_data_weather_means.csv` (from `primary_contrast.csv`) |
| `figures/daily_rentals.png` | Daily total rentals over 2011-2012 | `figures/plot_data_daily_rentals.csv` (from `data/raw/day.csv`) |
| `figures/residuals_vs_fitted.png` | Residuals vs fitted values (step 03) | `coefficients.csv`, model refit in step 03 |
| `figures/residuals_vs_date.png` | Residuals vs date (step 03) | `coefficients.csv`, model refit in step 03 |

The weather-means chart plots unadjusted means only. It contains no
confidence intervals and no adjusted estimates; the adjusted estimates are in
`adjusted_model_autonomous.md`. Category 4 has no observations, so its slot is
annotated as undefined rather than drawn at zero.

