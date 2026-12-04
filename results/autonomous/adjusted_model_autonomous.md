# Adjusted model - autonomous implementation

Produced by `src/autonomous/03_adjusted_model.py` at 2026-12-03T15:53:52Z.

This is the single specification fixed in `plan.md` section 5. No variable
was added, removed or transformed after seeing results, and no model search
was performed.

```
cnt ~ C(weathersit, ref=1) + temp + hum + windspeed + C(mnth) + C(yr) + C(weekday) + holiday
```

Estimated in patsy syntax as `C(weathersit, Treatment(reference=1))`, which encodes the same reference
category (weathersit = 1). `weathersit` is treated as categorical, never as a
numeric scale.

## Adjusted weather coefficients (HAC, maxlags = 7)

Reference category: weathersit = 1. Units: rentals per day, holding the
other covariates fixed. 95% intervals are normal (z-based).

| Term | Estimate | HAC SE | z | p | 95% CI low | 95% CI high |
|---|---|---|---|---|---|---|
| weathersit = 2 | -456.049 | 87.150 | -5.233 | 1.669e-07 | -626.860 | -285.238 |
| weathersit = 3 | -1,981.521 | 267.747 | -7.401 | 1.355e-13 | -2,506.296 | -1,456.745 |

Category 4 has no observed days and cannot enter the design matrix, so no
category-4 coefficient exists.

## Fit

| Quantity | Value |
|---|---|
| Observations | 731 |
| Design-matrix rank | 25 (no exact collinearity) |
| R-squared | 0.829030 |
| Adjusted R-squared | 0.823218 |
| Residual standard error | 814.510 rentals/day (sqrt(SSE/df_resid)) |

All 731 rows enter the model; no observations are dropped. Source:
`results/autonomous/model_fit.txt`, `results/autonomous/coefficients.csv`.

## How to read the intervals

HAC standard errors address autocorrelation and heteroskedasticity in the
residuals. They do not validate a linear model for a skewed count outcome,
and they do not turn a 21-day category into a precise estimate. An interval
that spans zero is inconclusive, not evidence of no association.

## Figures

- `results/autonomous/figures/residuals_vs_fitted.png`
- `results/autonomous/figures/residuals_vs_date.png`

