# Plan — Weather and daily bike rental demand

**Status:** agreed plan, saved before execution. **No analysis has been run and
no result files have been created.** `results/` currently contains only the data
audit (`data_audit.md`, `raw_file_hash.txt`) produced by `src/00_audit.py`.

Owner: Karlo. Plan written 2026-12-02.

---

## 1. Question

How does mean daily rental demand differ across the observed weather categories,
and does the association remain when accounting for other measured factors?

## 2. Prediction, stated before the main analysis

Category 3 has fewer rentals than category 1 on average.

- A **non-negative** difference (mean 3 − mean 1 ≥ 0) contradicts this
  directional prediction.
- An **imprecise** adjusted estimate is **inconclusive**, not proof of no
  relationship.

This prediction is recorded here, before any `cnt` value has been summarised, so
it cannot be revised after seeing the answer.

## 3. Data

- **File:** `data/raw/day.csv` only. SHA-256 pinned in
  `results/raw_file_hash.txt`.
- **Unit of observation:** one calendar day. `dteday` is unique across all 731
  rows; `hr` is absent. Counts are daily totals, not hourly observations.
- **Outcome:** `cnt`.
- **Rows:** 731 in, 731 used. Zero missing values, zero full-row duplicates,
  zero duplicate dates, zero negative values in count or weather columns
  (source: `results/data_audit.md`, script `src/00_audit.py`).
- **Integrity:** `cnt = casual + registered` in all 731 rows.

## 4. Primary result

**mean(cnt | weathersit = 3) − mean(cnt | weathersit = 1)**, expressed in
rentals per day.

Reporting requirements:

- Report **counts and means for every observed weather category** (1, 2, 3).
- Category 4 has **no observed days**; report `n = 0` with the mean marked
  *undefined*. Do not report it as 0 and do not omit the row.
- **Do not pool categories.**
- **Do not choose contrasts after seeing results.** The only contrast of
  interest is 3 vs 1, fixed here.
- Use **all valid days**. Do not drop duplicates, missing rows or outliers
  silently. If a problem appears, **stop for a documented decision** rather than
  handling it quietly.

## 5. Secondary analysis

Single OLS specification, fixed in advance:

```
cnt ~ C(weathersit, ref=1) + temp + hum + windspeed
      + C(mnth) + C(yr) + C(weekday) + holiday
```

- Categorical `weathersit` with **reference category 1**.
- Normalized `temp`, `hum`, `windspeed` entered as-is.
- Categorical month, year and weekday; `holiday` as given (0/1).
- **Do not** add `season` alongside month.
- **Do not** add `workingday` alongside weekday and holiday.
- **Do not** add `atemp` alongside `temp`.
- **Do not** use `casual`, `registered` or `instant` as predictors.
- Sort by date before fitting and before any time-series diagnostic
  (`dteday` is already strictly increasing).
- **HAC (Newey–West) standard errors with `maxlags=7`.**
- Report **95% confidence intervals** for the adjusted weather coefficients
  (category 2 and category 3, relative to category 1).
- Keep temperature **normalized**. Do not convert it to Celsius.

HAC is a **limited adjustment**. It addresses autocorrelation and
heteroskedasticity in the standard errors; it does not validate a linear model
on a skewed count outcome, and it is not a guarantee of valid inference.

## 6. Diagnostics to report (not to "fix")

- Design-matrix rank and condition number; confirm no exact collinearity.
- Residual patterns: residuals vs fitted, residuals vs date.
- Serial correlation: Durbin–Watson and Breusch–Godfrey.
- Small groups: tally of thin or empty cells in the weather × month,
  weather × year and weather × weekday tables.
- Influence of extreme `cnt` values, reported but **not** acted on.

## 7. Prohibitions

- **No automatic model search.**
- **No significance-driven changes** to variables, functional form or
  reference categories.
- No dropping of rows without a documented, pre-stated reason.
- No conversion of normalized weather values to physical units.
- No causal language. **All conclusions are associations.**

## 8. Interpretation requirements

The write-up must discuss:

- **Time trends** — year is included, but a two-level year term absorbs only a
  level shift, not gradual growth or within-year drift.
- **Omitted variables** — unmeasured events, holidays outside the DC calendar,
  station siting, non-linear weather response, unobserved demand shocks.
- **Sparse categories** — 21 days in category 3; none in category 4.
- **Limits of a linear count model** — additive linear mean, constant-effect
  covariates, the possibility of negative fitted values, and the fact that a
  Poisson/negative-binomial model would be a different specification.
- **Seasonality left in month** — because `season` is excluded, only
  month-level (not within-month) seasonal variation is controlled.

## 9. Data problems flagged before execution

The following are known now and must be reflected in the write-up. Figures marked
† are provisional design-check counts, not yet persisted to `results/`; step 0
below writes them to `results/design_checks.md`.

1. **Category 3 is small.** 21 of 731 days (2.9%).
2. **Category 4 never occurs.** 0 days; cannot enter any contrast.
3. **Category 3 is unevenly spread** † — no days in May, June or August; 15 of
   the 21 fall in 2011. The crude gap is largely a late-2011 cold-month
   comparison, and the month/year-adjusted estimate draws on thin within-month
   variation.
4. **One empty weekday cell** † — category 3 has no Fridays, so the adjusted
   category-3 estimate is not informed by Fridays.
5. **`holiday` is nearly a Monday indicator** † — 21 holiday days, all weekdays,
   15 on Mondays, none on weekends. With `C(weekday)` in the model the holiday
   term is weakly identified (6 non-Monday holidays). Report, do not "fix".
6. **`weekday` coding is inferred, not documented.** Consistent with
   0 = Sunday … 6 = Saturday (0 mismatches against `dteday`), but `Readme.txt`
   does not state the encoding. Label it as inferred in every table.
7. **`season` documentation conflict, sidestepped.** The local `Readme.txt` says
   1 = spring; the upstream UCI documentation and the data both indicate
   1 = winter. Since `season` is excluded, the conflict cannot enter the model —
   but it remains unresolved as a documentation fact.
8. **Raw-folder instability.** `hour.csv` was present then absent during the
   audit session, and `day.csv` was transiently locked by another process.
   Neither was caused by this project. Any run must re-verify the SHA-256 first
   and stop if it differs.

## 10. Execution steps

| Step | Script (to be written) | Output |
|---|---|---|
| 0 | `src/01_design_checks.py` | `results/design_checks.md` — category counts and cross-tabs, rank/condition check. No outcome. |
| 1 | `src/02_primary_contrast.py` | `results/primary_contrast.md`, `results/primary_contrast.csv`, `results/verification_for_excel.csv` |
| 2 | `src/10_adjusted_supervised.py` | `results/adjusted_model.md`, `results/figures/*.png` |
| 3 | `src/20_adjusted_autonomous.py` | `results/adjusted_model_autonomous.md` |
| 4 | `src/30_compare_implementations.py` | `results/implementation_comparison.md` |

Rules for all steps:

- Run Python with `uv run`.
- Every reported number must be written by a script into `results/`; the
  write-up names the script that produced it.
- Report row counts before and after every filter, merge or drop, with the
  reason. Expected: no exclusions at all.
- Preserve earlier results; do not overwrite a previous file when running a
  comparison or correction.
- No randomness is anticipated. If any resampling is introduced, fix and record
  the seed.
- Log prompt, output, date and model name/version for every model call under
  `prompts/` and `evidence/`.

## 11. Verification

- **Two independent implementations.** Step 2 is written supervised; step 3 is
  written by a fresh autonomous agent given only this specification, with no
  access to step 2's code. Step 4 compares coefficients, standard errors and
  confidence intervals and reports divergence instead of choosing a winner.
- **Manual check in Excel.** `results/verification_for_excel.csv` exposes
  `dteday`, `weathersit` and `cnt` for categories 1 and 3 so that
  `AVERAGEIFS`/a pivot table reproduces mean(3) − mean(1) directly from
  `data/raw/day.csv`. The manual figure and the script figure must agree
  exactly; disagreements are investigated, not averaged.
- **Input pinning.** Every run is identified by the `day.csv` SHA-256 in
  `results/raw_file_hash.txt`.

## 12. Recorded environment

| Component | Version |
|---|---|
| statsmodels | 0.15.0 |
| numpy | 2.5.5 |
| pandas | 3.1.2 |
| scipy | 1.18.1 |
| Python | 3.15.2 |
| uv | 0.13.12 |

Model: **DeepSeek V4.1 Flash Free** (`opencode` / `deepseek-v4.1-flash-free`),
recorded by its session-exposed name. No separate build version is available
from the harness, so none is asserted.

## 13. Open decisions (not yet agreed — do not assume)

These are reporting/inference choices outside the fixed specification above. The
analysis can run without them; each must be decided explicitly, not chosen after
seeing results.

1. **Crude-difference CI.** Report the point estimate alone (as specified), or
   also a Welch 95% CI on the unadjusted gap? Recommendation: include it.
2. **HAC lag sensitivity.** Keep `maxlags=7` only, or pre-register one
   `maxlags=14` check as robustness? Recommendation: keep 7 only, to stay
   exactly in spec.
3. **Excel hand-off format.** Raw category-1/3 subset, pre-computed summary, or
   both? Recommendation: both.
4. **Diagnostic plots.** Save PNGs under `results/figures/`, or text-only
   diagnostics? Recommendation: save the plots.

## 14. What this plan cannot establish

- It cannot establish that weather *causes* changes in rental demand.
- It cannot estimate anything about category 4 (heavy rain / snow + fog), which
  has no observed days.
- It cannot separate a weather effect from other things that co-occur with bad
  weather (fewer leisure trips, school calendars, incidents, holidays missing
  from the DC calendar).
- With 21 category-3 days, a precise adjusted estimate is unlikely regardless of
  method; an inconclusive adjusted result must be reported as inconclusive.
