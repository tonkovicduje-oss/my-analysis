# How daily bike rentals differed across weather categories

**Author:** Duje Tonkovic

**Course:** Business Analytics

**Data:** daily bike rentals in Washington, D.C., 1 January 2011 to 31 December 2012 (731 days).

**One-sentence answer:** days recorded as weather category 3 averaged far fewer rentals than category 1 days, and a substantial negative difference remained after adjustment for the other measured factors.

---

## Summary

This report asks how mean daily bike rentals differed across the weather categories recorded in the data, and whether the difference between category 3 and category 1 remained after accounting for temperature, humidity, wind speed, month, year, weekday and holiday.

Category 3 days averaged 1,803.29 rentals per day, against 4,876.79 on category 1 days. The unadjusted difference (category 3 minus category 1) was **−3,073.50 rentals per day**. After adjustment, the estimated difference was **−1,981.52 rentals per day** (HAC 95% confidence interval **−2,506.30 to −1,456.75**). Category 2 also differed from category 1, by −456.05 rentals per day (95% CI −626.86 to −285.24).

All of these are **associations, not causal effects**. The data are observational daily totals, and weather is not randomly assigned.

Two independently written implementations of the analysis — one built step by step under supervision, one written autonomously from the same specification — produced identical estimates, standard errors and intervals. A later rerun in a clean, separate folder reproduced every result table and figure byte-for-byte. The manual checks recorded in `verification.md` covered data facts, one independent Excel recalculation of the headline figure, visual checks of the figures, and reviews of the saved outputs and agent reports.

---

## 1. Research question

The question has two parts, in plain language:

1. **How did daily rentals differ across weather categories?** On days in each observed weather category, what did the average day look like?
2. **Did the category 3 versus category 1 difference change after adjustment?** Category 3 days may also differ from category 1 days in temperature, season, year and day of week. The second question asks how much of the raw difference remains once those measured factors are held constant in a regression.

Before the analysis, the plan recorded the directional prediction that category 3 would have fewer rentals than category 1. The observed sign is consistent with that prediction.

---

## 2. Data and design

- **Unit of observation:** one calendar day. `dteday` is unique across all 731 rows.
- **Outcome:** `cnt`, total daily rentals.
- **Input:** `data/raw/day.csv`, SHA-256 `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be`, pinned in `results/raw_file_hash.txt`.
- **Sample:** 731 rows in, 731 used. No missing values, no duplicate rows, no duplicate dates, no excluded days.
- **Weather categories:** four codes in the source data, of which three occur.

The weather variable is categorical. Category 1 is the reference group in every comparison.

**Model.** One OLS regression was fixed in advance:

```
cnt ~ C(weathersit, reference = 1) + temp + hum + windspeed
      + C(mnth) + C(yr) + C(weekday) + holiday
```

It uses n = 731 days, k = 25 parameters and 706 residual degrees of freedom. Standard errors are heteroskedasticity- and autocorrelation-robust (Newey–West, Bartlett kernel, 7 lags) with **no finite-sample correction**, and the 95% intervals use the normal (z) basis. No model search, variable selection, row removal or recoding was performed.

Sources: `results/workflow/model_summary.txt` and `results/workflow/coefficients.csv`, produced by `src/workflow/03_model.py`; the same specification is recorded in `results/comparison/model_specification.csv`.

---

## 3. Unadjusted comparison

| Weather category | Days | Mean rentals/day | SD | Median |
|---|---:|---:|---:|---:|
| 1 (reference) | 463 | 4,876.79 | 1,879.48 | 4,844 |
| 2 | 247 | 4,035.86 | 1,809.11 | 4,040 |
| 3 | 21 | 1,803.29 | 1,240.28 | 1,817 |
| 4 | 0 | undefined | undefined | undefined |

The exact source descriptions for each code are reproduced in `data/README.md`; the labels are not paraphrased here to avoid inventing meanings.

Category 4 has no observed days. Its mean is **undefined, not zero**, and it cannot enter any comparison.

The crude difference, **mean(category 3) − mean(category 1)**, is **−3,073.5004628201173 rentals per day**. The full-precision values are in `results/workflow/weather_summary.csv` and `results/workflow/headline.csv`, produced by `src/workflow/02_describe.py`.

---

## 4. Adjusted comparison

| Contrast | Estimate (rentals/day) | HAC SE | 95% CI | p-value |
|---|---:|---:|---|---:|
| Category 2 vs 1 | −456.05 | 87.15 | −626.86 to −285.24 | 1.67e−07 |
| Category 3 vs 1 | **−1,981.52** | 267.75 | **−2,506.30 to −1,456.75** | 1.35e−13 |

Holding the other measured factors in the model constant, category 3 days were estimated to have **1,981.52 fewer rentals per day** than category 1 days, with a 95% confidence interval from −2,506.30 to −1,456.75 rentals per day. The interval excludes zero.

The adjusted estimate is smaller in magnitude than the crude gap (−3,073.50). Adjustment therefore moved the estimate toward zero, which indicates that category-3 and category-1 days also differ on the measured covariates included in the model. The two quantities answer different questions — the crude gap describes the raw group difference, while the adjusted estimate describes the difference conditional on those covariates. The adjusted estimate remains clearly negative.

Full precision: estimate −1981.5206739063137, SE 267.7474680274313, CI −2506.2960681918685 to −1456.7452796207588 (`results/workflow/coefficients.csv`).

---

## 5. Diagnostics

The model has an R² of 0.829 and a condition number of 34.01, with a full-rank design matrix (rank 25). Diagnostics were reported, not acted on.

- **Residual autocorrelation is strong.** Durbin–Watson is 1.0687, and the Breusch–Godfrey LM(7) statistic is 176.12 (p ≈ 1.3e−34). HAC standard errors allow for autocorrelation up to the chosen lag window; they do not repair a mis-specified mean function.
- **The linear form produces impossible fitted values on a few days.** Three of 731 fitted values are negative, the smallest being −1,274.98 rentals/day.
- **Influence is concentrated.** 43 of 731 days exceed the Cook's D threshold of 4/n = 0.005472. The largest is 2012-10-29 (22 rentals, category 3), with Cook's D 0.06348. The largest absolute standardized residual belongs to a different day, 2012-10-30 (−4.941, 1,096 rentals, category 2). Both are reported and neither was removed.

Source: `results/workflow/diagnostics.md`, produced by `src/workflow/03_model.py`.

---

## 6. What the two runs agreed on

The project contains two complete implementations of the same analysis:

- a **supervised** run, built and approved one script at a time (`src/workflow/`);
- an **autonomous** run, written by a separate agent from the same written specification, with no access to the supervised code or results (`src/autonomous/`).

They agree on everything numerical that both stored:

- **Coefficients:** all 25 terms match exactly on estimate, HAC standard error, test statistic, p-value and both confidence limits. The largest absolute difference on any field is **0.0**.
- **Crude comparison:** both runs report the same category counts, means, standard deviations, medians and the same crude gap, −3073.5004628201173.
- **Diagnostics:** of 23 compared quantities, 9 are exactly equal, 10 agree within the coarser file's display precision, 4 are stored by only one run, and **none differs**.
- **Settings:** same formula, same reference category, same HAC kernel and lag length, same z-based intervals, same n, k and residual degrees of freedom.

The supervised run read the derived daily file; the autonomous run read the raw file directly. Both inputs are hash-pinned, and the derived file reproduced byte-for-byte in the clean-folder rerun.

They differ in **process, documentation and presentation**, not in results. The supervised run proceeded in four approved steps; the autonomous run ran as a single eight-script pipeline. The supervised daily-rentals figure marks the 21 category-3 days; the autonomous figure does not. The autonomous run's prose misstates the HAC correction (Section 9).

Source: `results/comparison/comparison.md`, `comparison_summary.csv`, `coefficients_comparison.csv` and `diagnostics_comparison.csv`, produced by `src/comparison/01_compare.py` and `src/comparison/02_write_documents.py`.

---

## 7. Verification: manual checks and automated checks

`verification.md` records 12 manual checks. They are not all the same kind of check, and they are separate from the automated checks that the scripts perform.

| Check | What was checked | Kind of check |
|---|---|---|
| 1 | 731 rows and 16 columns; header row identified | Data fact |
| 2 | Date range 1 Jan 2011 to 31 Dec 2012 | Data fact |
| 3 | `casual + registered = cnt` for the first five rows | Spot check |
| 4 | Category counts sum to 731; headline label names 3 minus 1 | Arithmetic and label consistency; means not recomputed |
| 5 | Formula, n, reference category, HAC setting and weather estimates against the plan and saved table | Consistency review; regression not recomputed |
| 6 | Both figures opened and inspected for labels, counts and readability | Visual check |
| 7 | Category counts, means and headline difference recalculated in Excel with COUNTIF and AVERAGEIF | **Independent recomputation** |
| 8 | `mistakes.md` populated after being found empty | Documentation review |
| 9 | Restored result files and manifest hashes reviewed | Review of agent-performed work |
| 10 | Autonomous model report and four figures reviewed | Visual and consistency review |
| 11 | Crude and adjusted values compared across the two runs | Review of saved outputs |
| 12 | Reproduction summary and file comparisons reviewed | Review of saved outputs |

Only **Check 7** independently recomputes the reported category statistics and headline from the full raw data. Check 3 independently checks one arithmetic identity on five rows. Checks 4, 6 and 10 are consistency or visual checks. Checks 5, 9, 11 and 12 review saved outputs or agent-performed checks rather than recomputing them. Checks 1 and 2 are simple data facts, and both are recorded as passed in `verification.md`.

The **automated** checks are a separate layer:

- each analysis script writes pass/fail lines for the conditions it depends on — step 1 alone records 32 validations (`results/workflow/prepare_log.md`, produced by `src/workflow/01_prepare.py`);
- the autonomous run records 35 design checks (`results/autonomous/checks.csv`, `src/autonomous/01_design_checks.py`) and 5 contrast checks (`results/autonomous/checks_contrast.csv`, `src/autonomous/02_primary_contrast.py`);
- the comparison checks 25 coefficient terms and 23 diagnostics across the two runs (`src/comparison/01_compare.py`);
- the reproduction checks 53 files by SHA-256 and by content (`src/reproduction/01_compare.py`).

Automated checks confirm internal consistency and reproducibility. They do not replace an independent calculation, which is what Check 7 provides.

---

## 8. Reproduction in a clean folder

Both analyses were re-run from scratch in an empty folder outside the project, using only the source code, the pinned raw data and a fresh virtual environment built from `uv.lock`. The five documented commands were run unchanged.

Result: **53 files compared, 0 unexplained differences.**

- All **18** substantive CSV result files and all **8** PNG figures are byte-identical to the originals, including the derived data file and every coefficient table.
- 19 files differ only in run timestamps or absolute paths; 2 differ only in an artifact count; 3 are run manifests; 3 are hand-written documents that no script produces.
- The original project was not modified: 85 of 86 checked hashes still match. The single exception is the already-documented `logs/07_final_verify.log` hash (Section 9).

The crude gap and all 25 model terms therefore reproduce exactly. Source: `results/reproduction/summary.csv` and `reproduction_report.md`, produced by `src/reproduction/01_compare.py`.

---

## 9. Limitations and documentation issues

**Design limitations.**

1. **Associations only.** Weather is observed, not assigned. Days with bad weather also differ in unmeasured ways — cancelled events, school calendars, holidays missing from the local calendar, demand shocks, station siting and non-linear weather responses.
2. **Category 3 is small and unevenly spread.** It contains 21 of 731 days. Fifteen fall in 2011, there are no category-3 days in May, June or August, and none on Fridays. The adjusted category-3 estimate therefore rests on thin within-month variation and is not informed by Fridays.
3. **Category 4 is not estimable.** It has no observed days.
4. **The linear count model is an approximation.** It imposes an additive linear mean, can produce negative fitted values (it does on 3 days), and a Poisson or negative-binomial model would be a different specification.
5. **Residual autocorrelation is strong.** HAC standard errors address the uncertainty consequences up to 7 lags, but they do not fix a mean function that may be incomplete.
6. **Seasonality is controlled only at month level.** `season` was excluded because of a documentation conflict, so within-month seasonal variation is not controlled. The two-level year term absorbs a level shift, not gradual growth or within-year drift.
7. **`holiday` has limited independent variation.** There are 21 holiday days, 15 of them Mondays. Most holiday variation therefore coincides with Monday, so the holiday term has limited independent variation once weekday is controlled. This is a statement about the data, not a claim that the term is uninformative.
8. **`weekday` coding is inferred, not documented.** It is consistent with 0 = Sunday to 6 = Saturday, but the source documentation does not state the encoding.
9. **Influence was reported, not acted on.** No day was removed, trimmed or reweighted.

**Documentation issues.**

- **HAC wording.** The autonomous run's prose says the finite-sample correction is on (`results/autonomous/model_fit.txt` line 21; `results/autonomous/implementation_choices.md` line 67; `src/autonomous/03_adjusted_model.py` lines 8 and 91). The computation is **uncorrected** HAC: the installed statsmodels default is `use_correction=False`, and neither fit passes the option. The same autonomous file contradicts itself at line 78, which says "without small sample correction". This is a genuine documentation error with **no numerical effect**: both runs store identical uncorrected HAC standard errors.
- **Stale log hash.** The autonomous artifact inventory records SHA-256 `feb6d365…` for `results/autonomous/logs/07_final_verify.log`, but the current file hashes to `22d834e2…` at the same 256 bytes. The cause is the run order: `07_final_verify.py` hashes the logs before `run_all.py` writes the completed 07 log, so a re-run can record the previous run's log. The previous content is not recoverable. No numerical result depends on this log. Of 57 manifest references, 55 match; the 2 mismatches are this same file referenced twice.
- **Minor bookkeeping.** Two precision/label clarifications and one choices-index status inconsistency are recorded in `results/comparison/documentation_issues.csv` (D-005, D-006, D-008). The files named `evidence/instructions_before_workflow.md` and `evidence/plan_before_workflow.md` were created after the supervised workflow, so they are not pre-run evidence (D-007).

---

## 10. Conclusion

Across 731 days in 2011–2012, days recorded as weather category 3 averaged 1,803.29 rentals per day, compared with 4,876.79 on category 1 days — a crude difference of −3,073.50 rentals per day. After adjustment for temperature, humidity, wind speed, month, year, weekday and holiday, the estimated difference was −1,981.52 rentals per day, with a 95% confidence interval of −2,506.30 to −1,456.75. The association is negative, substantial and imprecisely located, and it rests on only 21 category-3 days. It should be read as an association, not as the causal effect of weather.

The two independent implementations agree exactly on every stored coefficient, standard error, interval and diagnostic. One manual check independently reproduces the headline figure, and a clean-folder rerun reproduces every result file byte-for-byte. The remaining issues are documentation and provenance issues, not disagreements between analyses.

---

## Appendix A. Where each number comes from

| Number | Value | File | Producing script |
|---|---|---|---|
| Category days, total | 463 + 247 + 21 + 0 = 731 | `results/workflow/weather_summary.csv` | `src/workflow/02_describe.py` |
| Category counts | 463 / 247 / 21 / 0 | `results/workflow/weather_summary.csv` | `src/workflow/02_describe.py` |
| Category means | 4,876.786177 / 4,035.862348 / 1,803.285714 | `results/workflow/weather_summary.csv` | `src/workflow/02_describe.py` |
| Crude gap | −3,073.5004628201173 | `results/workflow/headline.csv` | `src/workflow/02_describe.py` |
| Adjusted cat 3 vs 1 | −1,981.5206739063137; CI −2,506.2960681918685 to −1,456.7452796207588 | `results/workflow/coefficients.csv` | `src/workflow/03_model.py` |
| Adjusted cat 2 vs 1 | −456.04890013471885; CI −626.8600685940416 to −285.23773167539605 | `results/workflow/coefficients.csv` | `src/workflow/03_model.py` |
| n, k, residual df | 731 / 25 / 706 | `results/workflow/model_summary.txt` | `src/workflow/03_model.py` |
| R² | 0.829 | `results/workflow/model_summary.txt` | `src/workflow/03_model.py` |
| Durbin–Watson | 1.0687 | `results/workflow/diagnostics.md` | `src/workflow/03_model.py` |
| Breusch–Godfrey LM(7) | 176.1225; p 1.283e−34 | `results/workflow/diagnostics.md` | `src/workflow/03_model.py` |
| Negative fitted values | 3; minimum −1,274.98 | `results/workflow/diagnostics.md` | `src/workflow/03_model.py` |
| Cook's D days above 4/n | 43 | `results/workflow/diagnostics.md` | `src/workflow/03_model.py` |
| Largest Cook's D | 2012-10-29; 0.06348179199797921 | `results/workflow/diagnostics.md` | `src/workflow/03_model.py` |
| Largest abs. standardized residual | 2012-10-30; −4.940998979666531 | `results/workflow/diagnostics.md` | `src/workflow/03_model.py` |
| Category-3 spread | 15 in 2011; no May/Jun/Aug; no Fridays | `results/workflow/diagnostics.md`; `results/autonomous/design_checks.md` | `src/workflow/03_model.py`; `src/autonomous/01_design_checks.py` |
| Holiday days / Mondays | 21 / 15 | `results/comparison/comparison_summary.csv` | `src/comparison/01_compare.py` |
| Cross-run coefficient match | 25/25 exact; max diff 0.0 | `results/comparison/coefficients_comparison.csv` | `src/comparison/01_compare.py` |
| Cross-run diagnostics | 9 exact, 10 within display, 4 not stored, 0 different | `results/comparison/diagnostics_comparison.csv` | `src/comparison/01_compare.py` |
| Manifest references | 57 checked, 55 match, 49 unique paths, 1 unique mismatch | `results/comparison/comparison_summary.csv` | `src/comparison/01_compare.py` |
| Reproduction | 53 files, 18/18 CSVs, 8/8 PNGs, 0 unexplained | `results/reproduction/summary.csv` | `src/reproduction/01_compare.py` |
| Originals unchanged | 86 checked, 85 match, 1 known mismatch | `results/reproduction/summary.csv` | `src/reproduction/01_compare.py` |

## Appendix B. Reproduction commands

```powershell
uv run python src/workflow/01_prepare.py
uv run python src/workflow/02_describe.py
uv run python src/workflow/03_model.py
uv run python src/workflow/04_plot.py
uv run python src/autonomous/run_all.py
uv run python src/comparison/01_compare.py --overwrite
uv run python src/comparison/02_write_documents.py --overwrite
uv run python src/reproduction/01_compare.py --repro-root <clean-folder> --overwrite
```

The first five commands were run in the clean folder; the comparison and reproduction commands were run against the saved originals.
