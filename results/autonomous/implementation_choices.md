# Implementation choices - autonomous run

Produced during the autonomous run on 2026-12-03. Every choice below was either
fixed by `plan.md`, pre-agreed with the owner before execution, or is a
mechanical detail of translating the fixed specification into code. No choice
was made after seeing an estimate.

## 1. Scope and paths

- Scope: design checks, crude contrast, the single adjusted OLS specification,
  diagnostics, and descriptive figures. This is plan steps 0-2 executed inside
  the autonomous tree, plus plan step 3.
- Code: `src/autonomous/`. Outputs: `results/autonomous/`. Nothing outside
  these two directories was written. `data/raw/` was opened read-only.
- The only earlier results file read was `results/raw_file_hash.txt`, used for
  the input-integrity gate.
- Note on project state: a directory listing showed `results/workflow/` and
  `results/checks/` exist, although `plan.md` says `results/` contains only the
  audit. Their contents were not read. This run does not interpret or depend
  on them.

## 2. Pre-agreed reporting decisions

Recorded before execution, from the owner's instruction:

1. Crude difference is a point estimate only; no Welch confidence interval.
2. HAC `maxlags = 7` only; no 14-lag sensitivity analysis.
3. PNG diagnostic plots are saved, including residuals vs fitted and
   residuals vs date.
4. No Excel hand-off file; the owner performs an independent check directly
   from raw data in Excel. It was not performed as part of this run.

## 3. Approved diagnostic defaults

- Breusch-Godfrey with `nlags = 7`, matching the HAC window. The chi-square LM
  statistic is the reported test; the F version is also printed for
  completeness.
- Thin cells counted at two thresholds: exactly 0, and 1-4. Counted over the
  three observed weather categories; the category-4 row is empty by
  construction and is reported separately.
- Extreme-`cnt` influence: top 5 by Cook's D and top 5 by absolute internally
  standardized residual, listed only. No observation removed, no refit.

## 4. Formula translation

`plan.md` writes `C(weathersit, ref=1)`. Patsy, the formula engine used by
statsmodels, does not accept `ref=` inside `C()`; it raises
`TypeError: C() got an unexpected keyword argument 'ref'`. The estimated
formula is therefore:

```
cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed
      + C(mnth) + C(yr) + C(weekday) + holiday
```

`Treatment(reference=1)` sets the same reference category (weathersit = 1) and
produces the same model. No other term, interaction, transformation or
reference level was changed. Default treatment contrasts are used for `mnth`
(reference 1), `yr` (reference 0) and `weekday` (reference 0).

## 5. Estimation details

- OLS via `statsmodels.formula.api.ols`, fitted on data sorted by `dteday`
  (already strictly increasing; asserted before fitting).
- Covariance: `cov_type="HAC"`, `maxlags=7`, kernel `bartlett` (statsmodels
  default for HAC), finite-sample correction left at the statsmodels default
  (`use_correction=True`).
- Inference: `use_t=False`, so p-values use the normal distribution. 95%
  confidence intervals are normal (z-based), computed as
  `estimate +/- z(0.975) * HAC SE` with `z(0.975)` from `scipy.stats.norm.ppf`.
  These were cross-checked against `results.conf_int()`, which uses the same
  distribution when `use_t=False`; the maximum absolute difference is recorded
  in `model_fit.txt`.
- No weights, no robust-to-cluster specification, no transformation of `cnt`,
  no standardization of predictors, no conversion of normalized weather values.
- `weathersit` enters as categorical only. Category 4 cannot enter (0 days).

## 6. Diagnostics details

- Durbin-Watson on OLS residuals, as reported by statsmodels.
- Breusch-Godfrey uses the OLS residuals and the original design matrix; HAC
  covariance plays no role in the test statistic.
- Influence measures come from `OLSInfluence` on the same fitted specification.
  Cook's D and internally standardized residuals are computed from the OLS
  fit; they are descriptive and do not feed back into estimation.
- Condition number is the 2-norm condition number of the design matrix as
  built (intercept, 0/1 dummies, normalized weather covariates). It is
  scale-dependent; no threshold was applied.
- Negative fitted values were checked and reported; they were not corrected,
  clipped or modelled away.

## 7. Data-handling details

- No rows filtered, merged or dropped: 731 read, 731 used, 0 dropped. Recorded
  in `primary_contrast.md` and `design_checks.md`.
- `cnt = casual + registered` was verified before summarising the outcome;
  maximum absolute difference 0 (`checks_contrast.csv`).
- Category 4 is retained as `n = 0` in tables with an undefined mean; the
  weather-means figure annotates it rather than drawing a zero bar.
- `weekday` names are labelled as inferred (0 = Sunday ... 6 = Saturday),
  consistent with the data but not documented by the source.
- `season` is not used anywhere, consistent with the fixed specification and
  the unresolved label conflict in `data/README.md`.
- No randomness is involved; no seed was needed. All steps are deterministic.

## 8. Output handling

- Scripts refuse to overwrite an existing output unless `--overwrite` is
  passed explicitly. `run_all.py` propagates `--overwrite` to its children.
- Each run writes `run_manifest.csv`, `environment.csv`,
  `artifacts_manifest.csv` (SHA-256 of every artifact) and
  `final_verification.md`.
- Three presentation-only corrections were made during the run, each followed
  by a full deterministic regeneration:
  1. Four design-check rows printed NumPy scalar reprs such as
     `[np.int64(0), np.int64(1)]`; they now print `[0, 1]`. This changes only
     strings in `checks.csv` and `design_checks.md`.
  2. The weather-means figure printed counts as `n = 463.0`; it now prints
     `n = 463`. This changes only `figures/weather_means.png`.
  3. The word "residual SD" was used for two different quantities. The model
     output now says "residual standard error (sqrt(SSE/df_resid))" and the
     diagnostics say "sample residual SD (ddof = 1)". This renames one row key
     in `diagnostics_summary.csv`; its value is unchanged.
  A hash comparison across the first and final runs showed every
  estimate-bearing artifact byte-identical: `coefficients.csv`,
  `weathersit_coefficients.csv`, `primary_contrast.csv`,
  `design_matrix_summary.csv`, `thin_cells.csv`, `weathersit_counts.csv`,
  `weathersit_crosstabs.csv`, `holiday_weekday.csv`, `influence_top.csv`, both
  plot-data CSVs and both residual plots. No estimate, standard error,
  interval, count or diagnostic moved. Remaining differences are embedded
  timestamps in `.md`/`.txt` files, the renamed diagnostics row key, and the
  two display fixes above.

## 9. Self-check, not independent verification

`self_check.md` is an **agent-performed self-check**: the crude difference was
recomputed from `data/raw/day.csv` using only the standard-library `csv`
module and exact integer sums, and compared with the pandas path
(maximum absolute difference 0). It is not independent verification by the
owner, and it does not replace the manual Excel check, which was declined for
this run.

## 10. Not done, by instruction

- No comparison with any other implementation.
- No reading of supervised scripts, results, logs or evidence.
- No changes to `plan.md`, `data/raw/` or any supervised output.
- No causal claims.
