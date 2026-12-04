# Comparison of the supervised and autonomous runs

Produced by `src/comparison/02_write_documents.py` from the tables in `results/comparison/`. The comparison is read-only: no model was fitted, no observation was removed, and no file from either run was modified.

## 1. Scope and method

The two completed runs are compared file-to-file:

- supervised: `src/workflow/` and `results/workflow/`;
- autonomous: `src/autonomous/` and `results/autonomous/`.

Coefficient tables are aligned by **term name**, not row order. Differences are computed from the saved full-precision values. A difference is called rounding only when it is within the coarser file's displayed precision; otherwise it is reported as different. No leave-one-out calculation, model refit, HAC sensitivity table or new figure was produced.

## 2. Inputs, sample and exclusions

| Item | Supervised | Autonomous | Match | Note |
|---|---|---|---|---|
| input_path | data/derived/workflow_daily.csv | data/raw/day.csv | different_by_design | Workflow reads the hash-pinned derived file; autonomous reads the raw file directly. |
| input_sha256 | 75c2c56f116c9ebbd9bcb06087c2b7fffc7b8f8225dd37d388aa7e1996cf19dc | a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be | different_by_design | Both hashes match their own pinned records. |
| rows_read | 731 | 731 | yes |  |
| rows_used | 731 | 731 | yes |  |
| rows_dropped | 0 | 0 | yes | No filter, merge or exclusion in either run. |
| columns | 16 | 16 | yes |  |
| date_first | 2011-01-01 | 2011-01-01 | yes |  |
| date_last | 2012-12-31 | 2012-12-31 | yes |  |
| model_n | 731 | 731 | yes |  |
| model_k | 25 | 25 | yes |  |
| df_resid | 706 | 706 | yes |  |
| design_rank | 25 | 25 | yes |  |
| category3_days | 21 | 21 | yes |  |
| category4_days | 0 | 0 | yes | Category 4 is not estimable in either run. |
| holiday_days |  | 21 | not_stored | Workflow results do not persist the holiday-day count; the same holiday term is in both formulas. |
| crude_gap_3_minus_1 | -3073.5004628201173 | -3073.5004628201173 | yes | Unadjusted point estimate only in both runs. |

Both runs use 731 rows and 16 columns, remove no row, and fit the same 25-parameter model with 706 residual degrees of freedom. The supervised run reads the hash-pinned derived file; the autonomous run reads the raw file directly.

## 3. Weather categories and the crude contrast

| weathersit | n | Mean cnt (both runs) | SD (both runs) | Median (both runs) | Max abs shared-field diff |
|---|---|---|---|---|---|
| 1 | 463 | 4,876.7862 | 1,879.4840 | 4,844.0 | 0.0 |
| 2 | 247 | 4,035.8623 | 1,809.1099 | 4,040.0 | 0.0 |
| 3 | 21 | 1,803.2857 | 1,240.2844 | 1,817.0 | 0.0 |
| 4 | 0 | undefined | undefined | undefined | undefined |

Category 4 has no observed days in either run; its mean is undefined, not zero. The crude gap (category 3 minus category 1) is -3073.5004628201173 rentals/day in both runs; the absolute cross-run difference is 0.0. The largest absolute difference across n, mean, SD and median is 0.0.

Sources: `results/workflow/weather_summary.csv`, `results/workflow/headline.csv`, `results/autonomous/primary_contrast.csv`; comparison in `weather_categories.csv`.

## 4. Model specification and the HAC correction

| Item | Supervised | Autonomous | Match |
|---|---|---|---|
| estimated_formula | cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed + C(mnth) + C(yr) + C(weekday) + holiday | cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed + C(mnth) + C(yr) + C(weekday) + holiday | yes |
| reference_weathersit | 1 | 1 | yes |
| covariance | HAC / Newey-West | HAC / Newey-West | yes |
| kernel | Bartlett | Bartlett | yes |
| maxlags | 7 | 7 | yes |
| finite_sample_correction_actual | off (False); use_correction not passed | off (False); use_correction not passed | yes |
| finite_sample_correction_claimed_in_prose | off (correct: 'without small sample correction') | on (incorrect: 'finite-sample correction on') | no |
| use_t | False (normal/z inference) | False (explicit) | yes |
| ci_basis | normal (z), 95% | normal (z), 95% | yes |

**Computation versus prose.** The installed statsmodels HAC branch uses `use_correction = kwds.get("use_correction", False)`. Neither fit call passes `use_correction`, so both runs compute **uncorrected** HAC standard errors. The supervised prose says so correctly. The autonomous prose says the correction is on in `results/autonomous/model_fit.txt` line 21 and `results/autonomous/implementation_choices.md` line 67; that is a genuine documentation error with no numerical effect. The same autonomous file contradicts itself at line 78, which says the correction is off.

Both runs use `use_t=False` and normal (z) 95% intervals. The full-precision standard errors are identical, so the computation is the same in both runs.

## 5. Coefficients and uncertainty

All 25 coefficient rows align by term name. All 25 terms match exactly on estimate, HAC SE, statistic, p-value and both confidence limits. The largest absolute differences are: estimate 0.0, SE 0.0, statistic 0.0, p-value 0.0, CI low 0.0, CI high 0.0.

| Term | Estimate (both runs) | HAC SE (both runs) | 95% CI (both runs) | Max abs field diff |
|---|---|---|---|---|
| weathersit 2 vs 1 | -456.04890013471885 | 87.15015674097049 | [-626.8600685940416, -285.23773167539605] | 0.0 |
| weathersit 3 vs 1 | -1981.5206739063137 | 267.7474680274313 | [-2506.2960681918685, -1456.7452796207588] | 0.0 |
| holiday | -738.5017095591086 | 260.7019268869258 | [-1249.4680969576775, -227.5353221605397] | 0.0 |

The values above are stored full precision, not the rounded chat summaries. `coefficients_comparison.csv` contains every term and every field, with the workflow value, autonomous value and actual difference side by side.

## 6. Diagnostics

| Metric | Workflow | Autonomous | Abs diff | Status |
|---|---|---|---|---|
| model_n | 731.0 | 731.0 | 0.0 | exact |
| model_k | 25.0 | 25.0 | 0.0 | exact |
| df_resid | 706.0 | 706.0 | 0.0 | exact |
| design_rank | 25.0 | 25.0 | 0.0 | exact |
| condition_number | 34.01 | 34.008153 | 0.0018469999999979336 | within_display_precision |
| r_squared | 0.829 | 0.8290296421 | 2.9642100000004667e-05 | within_display_precision |
| adjusted_r_squared | 0.823 | 0.8232176186 | 0.00021761860000002464 | within_display_precision |
| residual_mean | 0.0 | 2.71231e-13 | 2.71231e-13 | within_display_precision |
| residual_sd_sample_ddof1 | 801.0091 | 801.009078 | 2.199999994445534e-05 | within_display_precision |
| residual_standard_error |  | 814.510182 |  | not_stored |
| minimum_residual | -3943.24 |  |  | not_stored |
| maximum_residual | 2604.66 |  |  | not_stored |
| maximum_absolute_residual | 3943.24 | 3943.241065 | 0.001065000000380678 | within_display_precision |
| minimum_fitted | -1274.98 | -1274.975352 | 0.004648000000088359 | within_display_precision |
| negative_fitted | 3.0 | 3.0 | 0.0 | exact |
| durbin_watson | 1.0687 | 1.06867 | 2.999999999997449e-05 | within_display_precision |
| breusch_godfrey_lm | 176.1225 | 176.122534 | 3.399999999942338e-05 | within_display_precision |
| breusch_godfrey_lm_p | 1.283e-34 | 1.283e-34 | 0.0 | exact |
| breusch_godfrey_f | 31.6955 | 31.695454 | 4.5999999997548e-05 | within_display_precision |
| breusch_godfrey_f_p | 2.91572e-38 | 2.91572e-38 | 0.0 | exact |
| max_cooks_d | 0.063482 | 0.063482 | 0.0 | exact |
| n_cooks_above_4_over_n | 43.0 | 43.0 | 0.0 | exact |
| max_param_diff_vs_step03 |  | 0.0 |  | not_stored |

Status meanings: `exact` means the saved values are equal; `within_display_precision` means the difference is no larger than the coarser file's display unit; `not_stored` means one run does not persist that quantity; `different` would mean a difference larger than display rounding. No metric is `different`.

**Residual scale.** The 801.009078 / 814.510182 difference is not a disagreement. The saved values are:

| Quantity | Value | Definition |
|---|---|---|
| sample_sd_residuals | 801.009078 | sqrt(SSE / (n - 1)) |
| residual_standard_error | 814.510182 | sqrt(SSE / df_resid) |
| implied_sse_from_sample_sd | 468379346.4180394 | 801.009078^2 * 730 |
| implied_sse_from_residual_standard_error | 468379346.62666124 | 814.510182^2 * 706 |
| implied_sse_absolute_difference | 0.20862185955047607 | abs(SSE_a - SSE_b) |
| implied_sse_relative_difference | 4.4541216665393884e-10 | abs(SSE_a - SSE_b) / mean(SSE_a, SSE_b) |
| ratio_rse_to_sample_sd | 1.0168551198367317 | RSE / sample SD |
| expected_ratio_sqrt_730_over_706 | 1.016855119610272 | sqrt(730 / 706) |
| ratio_difference | 2.2645973984936063e-10 | abs(observed ratio - expected ratio) |

The implied SSE values differ by 2.086e-01 on a base of about 4.68e8 (relative difference 4.454e-10), which is stored rounding. The observed ratio is 1.0168551198367317; the expected ratio sqrt(730/706) is 1.016855119610272.

## 7. Influence and extreme days

| Measure | Run | Rank | Date | weathersit | cnt | Cook's D | Std resid |
|---|---|---|---|---|---|---|---|
| cooks_d | workflow | 1 | 2012-10-29 | 3 | 22 | 0.063482 | -4.3656 |
| cooks_d | workflow | 3 | 2012-10-30 | 2 | 1096 | 0.040659 | -4.941 |
| cooks_d | autonomous | 1 | 2012-10-29 | 3 | 22 | 0.06348179199797921 | -4.3655675735346495 |
| cooks_d | autonomous | 3 | 2012-10-30 | 2 | 1096 | 0.040658999119944 | -4.940998979666531 |
| abs_std_resid | autonomous | 1 | 2012-10-30 | 2 | 1096 | 0.040658999119944 | -4.940998979666531 |
| abs_std_resid | autonomous | 2 | 2012-10-29 | 3 | 22 | 0.06348179199797921 | -4.3655675735346495 |

The two days are different kinds of extreme. **2012-10-29** (category 3, `cnt` = 22) has the largest Cook's D, 0.06348179199797921. **2012-10-30** (category 2, `cnt` = 1096) has the largest absolute standardized residual, -4.940998979666531, but a smaller Cook's D, 0.040658999119944. A statement that names the Cook's D day as the largest standardized residual conflates the two rankings; the saved files agree with the distinction above.

## 8. Interpretations

Both runs are consistent on the main interpretive limits:

- estimates are conditional associations, not causal effects;
- HAC is a limited adjustment for autocorrelation and heteroskedasticity, not a repair for a mis-specified mean function;
- category 4 is not estimable because it has no observed days;
- negative fitted values occur and are reported, not clipped;
- no observation was removed, reweighted or re-specified in response to diagnostics.

The supervised run stores more residual-pattern tables (10 fitted-value bins and quarterly means). The autonomous run stores an explicit residual-standard-error label, a top-5 absolute-standardized-residual table and a model-refit identity check. Neither run contains a full written report; both stop at results and interpretation notes.

## 9. Figures

Both runs produce weather-means, daily-rentals, residuals-vs-fitted and residuals-vs-date figures. The substantive presentation difference is the daily-rentals graph: `src/workflow/04_plot.py` overlays the 21 category-3 days as markers, while `src/autonomous/06_plots.py` plots only the line. The supervised figure can therefore visually support a statement about the category-3 days; the autonomous figure cannot. This is a presentation difference, not a numerical one.

## 10. Implementation and instruction differences

The supervised run was executed in four approved steps (`01_prepare.py` to `04_plot.py`) with choices C-001 to C-019 recorded in `evidence/choices_workflow.md`. The autonomous run was executed as one eight-script pipeline with a small set of pre-agreed defaults and no access to the supervised scripts, results, logs or choices (except the pinned raw hash). Both runs resolved `ref=1` as `Treatment(reference=1)`, fitted exactly one model, and used the same HAC settings.

**Instruction snapshots.** The files `evidence/instructions_before_workflow.md` and `evidence/plan_before_workflow.md` are not pre-workflow snapshots. `evidence/SNAPSHOT_LIMITATION.md` records that they were created after the supervised workflow and after `plan.md` was last modified, so they cannot establish what was agreed before that run. The autonomous run's pre-agreed defaults are documented in `results/autonomous/implementation_choices.md`. The six quoted claims are user-supplied chat excerpts, not text stored in either result set; they are reviewed in `claims_review.md` on that basis.

**Provider/model record.** The project's only recorded model switch is in the `Project Setup` session, immediately before the first project prompt: `big-pickle` -> `deepseek-v4.1-flash-free`, both provider `opencode`. It predates both completed runs, so both ran on DeepSeek. The comparison session was interrupted by provider free-limit errors; its per-message model ID did not change. Exact timestamp and session identifiers: `prompts/model_call_log_comparison.md`.

## 11. Documentation and provenance findings

| ID | Category | File | Status |
|---|---|---|---|
| D-001 | documentation_error | results/autonomous/model_fit.txt | proposed correction; original preserved |
| D-002 | documentation_error | results/autonomous/implementation_choices.md | proposed correction; original preserved |
| D-003 | documentation_error | src/autonomous/03_adjusted_model.py | proposed correction; original run not modified |
| D-004 | internal_inconsistency | results/autonomous/model_fit.txt | proposed correction; original preserved |
| D-005 | precision_asymmetry | results/workflow/model_summary.txt | proposed clarification; original preserved |
| D-006 | ambiguous_label | results/workflow/diagnostics.md | proposed clarification; original preserved |
| D-007 | provenance_limitation | evidence/instructions_before_workflow.md; evidence/plan_before_workflow.md | documented limitation; originals preserved |
| D-008 | index_inconsistency | evidence/choices_workflow.md | proposed correction; original preserved |
| D-009 | manifest_mismatch | results/autonomous/logs/07_final_verify.log | unresolved provenance finding; original preserved |

The HAC correction error is the only documentation error that could change a reader's interpretation of the uncertainty. It does not change any number: both runs store identical uncorrected HAC standard errors. Proposed corrected wording is in `documentation_issues.csv`.

**Manifest check.** Every file referenced by the workflow manifest, the autonomous artifact manifest, the autonomous run manifest and the pinned input was checked. Of 57 references, 55 match on both SHA-256 and byte size. The 2 mismatches are the same file, `results/autonomous/logs/07_final_verify.log`, referenced twice. Its recorded hash is `feb6d365...`; its current hash is `22d834e2...`, at the same 256 bytes. `src/autonomous/07_final_verify.py` hashes logs before `src/autonomous/run_all.py` writes the completed 07 log, so on a re-run the manifest can record the previous run's log. The saved files are consistent with that mechanism, but the previous log content is not recoverable. This is an unresolved provenance finding, not a numerical disagreement; it was not repaired.

## 12. Divergence register

| Item | Classification | Evidence |
|---|---|---|
| Input source | different_by_design | Derived file vs raw file; both hash-pinned and unchanged. |
| Coefficients | identical | 25/25 terms exact on all six stored fields. |
| HAC SE and 95% CI | identical | 25/25 terms exact; same kernel, lags and z basis. |
| Weather counts and means | identical | n, mean, SD and median match exactly. |
| Diagnostics | identical within stored precision | 23 metrics: 9 exact, 10 within display precision, 4 not stored, 0 different. |
| Residual SD vs residual standard error | different_denominators, same fit | Implied SSE relative difference 4.454e-10. |
| Largest Cook's D vs largest standardized residual | different_rankings | 2012-10-29 vs 2012-10-30; both files agree. |
| HAC correction prose | documentation_error | Autonomous says correction on; computation and its own line 78 say off. |
| Daily-rentals figure | presentation_only | Supervised overlays category-3 days; autonomous does not. |
| 07 final-verify log hash | provenance_mismatch | Recorded hash does not match current log; cause identified in run order, previous content not saved. |
| C-004/C-005 index status | bookkeeping_inconsistency | Index says proposed; records say approved. |
| Snapshot filenames | provenance_limitation | Created after the supervised workflow; not pre-run evidence. |
| Execution process | different_by_design | Stepwise approvals vs single pipeline with pre-agreed defaults. |

## 13. Bottom line

- The two runs produce numerically identical coefficients, HAC standard errors, confidence intervals and diagnostics to the precision stored.
- The main genuine defect is the autonomous run's prose claim that the finite-sample correction is on; the computation is uncorrected HAC, as in the supervised run.
- The second genuine defect is the stale hash for `logs/07_final_verify.log` in the autonomous artifact inventory.
- The residual-SD vs residual-standard-error difference is a denominator difference, not a disagreement.
- The largest Cook's D day (2012-10-29) and the largest standardized residual day (2012-10-30) are different; any summary that conflates them is wrong.
- No run is a winner. They agree on the estimates and differ in process, documentation and presentation.

_All numbers above come from the CSV files in this directory; each table names its source file. The comparison itself was produced by `src/comparison/01_compare.py` and `src/comparison/02_write_documents.py`._
