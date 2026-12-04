# Verification ledger

This ledger separates **agent-performed checks** from **Karlo's manual verification**. They are not interchangeable. Checks 1-10 in `verification.md` include document review and visual inspection; they are not all independent Excel recalculations, and only Check 7 recomputes the headline from raw data.

## Agent-performed checks

| Check | What was checked | Saved evidence |
|---|---|---|
| Supervised prepare | 32 validation rows: hash, size, schema, dates, counts, sort, re-read identity | results/workflow/prepare_log.md |
| Supervised describe/model/plot | PASS/FAIL checks embedded in 02_describe.py, 03_model.py and 04_plot.py; their console logs were not persisted as separate files | src/workflow/02_describe.py, 03_model.py, 04_plot.py; results/workflow/*.csv |
| Supervised manifest | 11 entries; all matched current files in this comparison | results/workflow/manifest.csv; results/comparison/manifest_verification.csv |
| Autonomous design | 35 checks: schema, dtypes, ranges, dates, identity checks | results/autonomous/checks.csv |
| Autonomous contrast | 5 checks: rows read/used/dropped, cnt identity, negative counts | results/autonomous/checks_contrast.csv |
| Autonomous self-check | Stdlib-only recomputation of the crude contrast; largest absolute difference 0.000e+00 | results/autonomous/self_check.md |
| Autonomous hash gate | Raw SHA-256 and size match the pinned record at start | results/autonomous/input_manifest.md |
| Autonomous final verify | Raw hash rechecked at end; 37-file artifact inventory written | results/autonomous/final_verification.md; artifacts_manifest.csv |
| Comparison coefficient check | 25 terms aligned by name; 25 exact on all six fields | results/comparison/coefficients_comparison.csv |
| Comparison diagnostics check | 23 metrics compared; 0 classified different | results/comparison/diagnostics_comparison.csv |
| Comparison manifest check | 57 references checked; 55 match; 2 mismatches (same log, referenced twice) | results/comparison/manifest_verification.csv |
| Comparison read-only check | SHA-256 before and after for raw, derived, both manifests and key result files | results/comparison/hashes_before_after.csv |

The comparison's own checks are **agent-performed**. They do not become independent user verification because they are saved in `results/comparison/`.

## Karlo's manual verification (`verification.md`)

| Check | Type of review | What it does and does not establish |
|---|---|---|
| 1. Dataset size | Manual Excel row count | Confirms 731 data rows and 16 columns; does not verify values. |
| 2. Date range | Manual Excel inspection | Confirms 2011-01-01 to 2012-12-31. |
| 3. Rental totals | Manual Excel addition, first five rows | Confirms cnt = casual + registered for five rows, not all 731. |
| 4. Summary-table consistency | Manual calculator | Confirms category counts sum to 731 and the headline label direction; explicitly did not recalculate means. |
| 5. Specification/report consistency | Document comparison | Confirms formula, n, reference, HAC lags and reported weather estimates against saved outputs; did not independently recompute the regression. |
| 6. Figure presentation | Visual inspection | Confirms labels, units, rounded means and the category-3 legend in the supervised daily-rentals figure; does not verify every point. |
| 7. Independent headline | Manual Excel COUNTIF/AVERAGEIF | Independently recomputes counts, means and the crude gap from raw data; matches to displayed precision, not full stored precision. Does not verify the regression. |
| 8. Error-log completeness | Document review | Confirms entries are present in mistakes.md; does not verify every historical issue. |
| 9. Restoration review | Review of agent report | Reviews the agent's hash and restoration evidence; Karlo did not independently compute the hashes. |
| 10. Autonomous output review | Manual reading and visual inspection | Confirms settings visually and reviews the agent's hash claim; did not independently recompute the hash. Notes that the autonomous daily-rentals graph lacks category-3 markers. |

Check 7 is the only check that independently recalculates a reported number from raw data. Checks 1-4 and 7 are Excel-based; Checks 5, 8 and 9 are document reviews; Checks 6 and 10 are visual reviews. None of Checks 1-10 independently recomputes the adjusted regression coefficients or the HAC standard errors.

## What this comparison adds

- It verifies the **full stored precision** of the coefficient tables, not just displayed values.
- It checks every file referenced by both manifests, not only the manifest files.
- It records the one manifest hash mismatch and the one substantive documentation error without repairing either run.
- It keeps the claim review separate from Karlo's manual checks.
