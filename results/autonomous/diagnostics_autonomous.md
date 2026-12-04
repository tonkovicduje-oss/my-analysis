# Diagnostics - adjusted model (autonomous run)

Produced by `src/autonomous/04_diagnostics.py` at 2026-12-03T15:53:55Z.

Diagnostics are **reported, not acted on**. No observation was removed, no
variable was changed, and no alternative specification was fitted in
response to these numbers.

## Identity with the fitted model

The step-03 coefficients were re-derived from the same specification; the
maximum absolute difference is 0.000e+00. The diagnostic fit is
therefore the reported model, not a variant.

## Design matrix

- Rank: 25 of 25 columns, so no exact collinearity.
- Condition number (2-norm): 34.008. This depends on column scaling
  (0/1 dummies, normalized weather covariates) and is a diagnostic, not a
  pass/fail threshold.

## Serial correlation

- Durbin-Watson: 1.069 (2.0 indicates no first-order autocorrelation).
- Breusch-Godfrey LM, nlags = 7: statistic 176.123, p = 1.28e-34
  (chi-square, df = 7). F version: 31.695, p = 2.92e-38.

HAC(maxlags = 7) standard errors are a limited adjustment for the
serial-correlation and heteroskedasticity patterns these tests describe;
they do not repair a mis-specified mean function.

## Residual patterns

- `results/autonomous/figures/residuals_vs_fitted.png`
- `results/autonomous/figures/residuals_vs_date.png`

Residual mean 2.712e-13; sample residual SD (ddof = 1) 801.0 rentals/day; largest absolute residual 3,943.2.
No smoothing, transformation or outlier removal follows from these plots.

## Fitted values

- Minimum fitted value: -1,274.975 rentals/day.
- Negative fitted values: 3.

Negative fitted values occurred. They are reported as a limitation of an
additive linear model for a count outcome and were not corrected.

## Influence of extreme `cnt` values

Top 5 by Cook's D and top 5 by absolute internally standardized residual are
listed; 3 observations appear in both lists. 43
observations exceed the common 4/n = 0.0055 Cook's D reference
level. All are retained: dropping them would be a specification change.

| Measure | Rank | Date | weathersit | cnt | Fitted | Residual | Cook's D | Std resid |
|---|---|---|---|---|---|---|---|---|
| cooks_d | 1 | 2012-10-29 | 3 | 22 | 3,438.4 | -3,416.4 | 0.0635 | -4.366 |
| cooks_d | 2 | 2012-11-22 | 1 | 2425 | 5,215.2 | -2,790.2 | 0.0445 | -3.572 |
| cooks_d | 3 | 2012-10-30 | 2 | 1096 | 5,039.2 | -3,943.2 | 0.0407 | -4.941 |
| cooks_d | 4 | 2011-07-04 | 2 | 6043 | 3,508.9 | 2,534.1 | 0.0338 | 3.235 |
| cooks_d | 5 | 2012-12-25 | 2 | 1013 | 3,315.2 | -2,302.2 | 0.0312 | -2.951 |
| abs_std_resid | 1 | 2012-10-30 | 2 | 1096 | 5,039.2 | -3,943.2 | 0.0407 | -4.941 |
| abs_std_resid | 2 | 2012-10-29 | 3 | 22 | 3,438.4 | -3,416.4 | 0.0635 | -4.366 |
| abs_std_resid | 3 | 2012-12-24 | 2 | 920 | 3,911.5 | -2,991.5 | 0.0195 | -3.736 |
| abs_std_resid | 4 | 2012-11-22 | 1 | 2425 | 5,215.2 | -2,790.2 | 0.0445 | -3.572 |
| abs_std_resid | 5 | 2012-05-14 | 2 | 2843 | 5,693.3 | -2,850.3 | 0.0153 | -3.552 |

Source: `results/autonomous/influence_top.csv`,
`results/autonomous/diagnostics_summary.csv`.

## Small groups

Thin and empty cross-tabulation cells are tallied in
`results/autonomous/thin_cells.csv` and summarised in `design_checks.md`.
They are a property of the design, not a defect to be repaired.

