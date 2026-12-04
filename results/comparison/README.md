# Comparison outputs

Read-only comparison of the supervised run (`src/workflow/`, `results/workflow/`) and the autonomous run (`src/autonomous/`, `results/autonomous/`). Produced by `src/comparison/01_compare.py` and `src/comparison/02_write_documents.py`.

**Start here:** `comparison.md` for the summary, `claims_review.md` for the six user-supplied claims, and `comparison_summary.csv` for headline numbers.

## Files

| File | Contents |
|---|---|
| comparison.md | Main narrative: inputs, sample, specification, coefficients, diagnostics, influence, interpretations, figures and divergence register. |
| comparison_summary.csv | Headline cross-run scalars, each pointing to the table that produced it. |
| inputs_and_sample.csv | Input paths and hashes, rows read/used/dropped, columns, dates, model dimensions and crude gap. |
| model_specification.csv | Formula, references, HAC settings, actual vs claimed correction, inference basis and software versions. |
| weather_categories.csv | Category counts, shares, means, SDs, medians, extrema and cross-run differences. |
| coefficients_comparison.csv | All 25 terms, aligned by name, with workflow value, autonomous value and actual difference for every field. |
| diagnostics_comparison.csv | 23 diagnostics with values, absolute difference, tolerance and status. |
| residual_scale_reconciliation.csv | Why 801.009078 and 814.510182 are the same fit with different denominators. |
| influence_comparison.csv | Top-5 Cook's D and top-5 absolute standardized residual rows from both runs. |
| documentation_issues.csv | Genuine documentation errors and provenance findings, with proposed corrected wording. |
| manifest_verification.csv | Every file referenced by both manifests, the run manifest and the pinned input, with expected/actual hashes. |
| hashes_before_after.csv | Proof that the raw data, derived data, manifests and key result files were unchanged during the comparison. |
| claims_review.md | The six claims, each with verdict, saved evidence, limits and more precise wording. |
| verification_ledger.md | Separates agent-performed checks from Karlo's manual verification, Checks 1-10. |
| run_log.md | Commands, timestamps, environment, assertions and the no-refit/no-removal statement. |
| run_environment.csv | Machine-readable environment and run metadata. |
| manifest.csv | Inventory and hashes of the comparison outputs themselves. |

## Key findings

- All 25 coefficient terms match exactly on estimate, HAC SE, statistic, p-value and both confidence limits.
- The crude gap and category summaries match exactly.
- The autonomous run's prose incorrectly says the finite-sample correction is on; the computation is uncorrected HAC, as in the supervised run.
- The autonomous artifact inventory has one stale hash, for `logs/07_final_verify.log`; the cause is in the run order, and the previous content is not recoverable.
- The 801.009078 vs 814.510182 residual-scale difference is a denominator difference (730 vs 706), not a disagreement.
- The largest Cook's D day (2012-10-29) and the largest absolute standardized residual day (2012-10-30) are different.

## Non-goals

No model was fitted or refitted; no leave-one-out, DFBETA, HAC sensitivity table or new figure was produced; no observation was removed or reweighted; no file from either run was modified. The earlier runs and their logs are preserved unchanged.

## Reproduce

```powershell
uv run python src/comparison/01_compare.py --overwrite
uv run python src/comparison/02_write_documents.py --overwrite
```

The comparison is deterministic given the saved inputs. The `--overwrite` flag is needed only to regenerate comparison outputs; it never touches either original run.
