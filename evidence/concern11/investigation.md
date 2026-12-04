# Concern 11 — investigation report

**Status:** investigation and repair complete. The three exact originals were
restored from the recovered copies; all 11 manifest entries now match and the
raw-data hash is unchanged. No analysis script was re-run and the manifest was
not regenerated. The cause of the original rewrite remains unproven.

**Question.** Why do `weather_summary.csv`, `headline.csv` and `coefficients.csv`
no longer match `results/workflow/manifest.csv`, and did Step 17 cause it?

**Bottom line.**

- All three pre-rewrite files are recoverable **byte-for-byte** from the recorded
  tool output, and all three reconstructed files match the manifest's sha256 and
  byte count exactly. The manifest is correct for the originals.
- The current files keep the same rows, columns, headers, labels, notes and row
  order. The changes are numeric rounding/representation plus line endings (and
  boolean casing in `coefficients.csv`). No reported result changes at its
  displayed precision, but full stored precision is lost.
- Step 17 did **not** overwrite `progress.md`, `evidence/choices_workflow.md` or
  the two instruction/plan snapshots. It created them, and the 00:00 rewrite did
  not touch them.
- The cause of the 00:00:18–00:00:35 rewrite is **unknown/unproven**. The
  recorded evidence is consistent with a spreadsheet save, but no tool call or
  other log entry records the action.

**Provenance.** Figures below come from
`evidence/concern11/comparison.txt` and
`evidence/concern11/reconstructed_from_logs/reconstruction_ledger.csv`, produced
by `evidence/concern11/scripts/build_concern11_evidence.py`. The reconstruction
source is the `opencode.db` tool-output records listed in §1. This is an
investigation report in `evidence/`, not a results write-up.

---

## 1. Recovered original files and hash check

The originals were recovered from `Get-Content` output recorded in
`C:\Users\Karlo\.local\share\opencode\opencode.db`. The recorded output used the
same LF line endings and trailing newline as the original files, so the bytes can
be rebuilt exactly.

| File | Recovered bytes | Recovered sha256 | Manifest bytes | Manifest sha256 | Match |
|---|---:|---|---:|---|---|
| `weather_summary.csv` | 401 | `bb4f25b37d4906ac7a737cd011327cf278e2193eb6eee30005baf0cd55ff37ed` | 401 | same | **yes** |
| `headline.csv` | 653 | `791b627a05fa6c8509f862291a1059b73c81172d9c40ec949b0cd0871a33f47e` | 653 | same | **yes** |
| `coefficients.csv` | 4067 | `e26448674bcc35205b8216777d468fd2aefe5323a365333dde1086857d9901ea` | 4067 | same | **yes** |

Source records:

- `weather_summary.csv` — tool output at 2026-12-02 21:09:46, command
  `Write-Output "--- weather_summary.csv ---"; Get-Content ...`.
- `headline.csv` — tool output at 2026-12-02 21:09:59, the corrected version with
  integer day counts.
- `coefficients.csv` — tool output at 2026-12-02 21:13:55, command
  `Get-Content results\workflow\coefficients.csv; ...`.

The recovered files are stored under
`evidence/concern11/reconstructed_from_logs/`, with
`reconstruction_ledger.csv` recording source, bytes, hashes and line endings.
They are reconstructions from logs, **not** pre-workflow snapshots.

One intermediate `headline.csv` existed at 21:09:46 (657 bytes, day counts
`463.0` / `21.0`) and was replaced at 21:09:59 by the final 653-byte version
(day counts `463` / `21`). The manifest and the reconstruction use the final
version.

---

## 2. How each current CSV differs

All three files preserve every row, column, header, label, note, `ci_basis` and
row order. There are no added or removed rows or columns. The differences are:

| File | Bytes (orig → now) | sha256 (orig → now) | Differing data cells | Line endings |
|---|---:|---|---:|---|
| `weather_summary.csv` | 401 → 359 | `bb4f25b3…37ed` → `eb55bf08…5465` | 9 of 28 | LF → CRLF |
| `headline.csv` | 653 → 638 | `791b627a…f47e` → `dfd41dbd…598e` | 3 of 25 | LF → CRLF |
| `coefficients.csv` | 4067 → 2984 | `e2644867…01ea` → `3b2abd86…dbec` | 175 of 250 | LF → CRLF |

### `weather_summary.csv`

- The three numeric statistics (`mean_cnt`, `sd_cnt`, `median_cnt`) for the three
  observed categories were rounded to 6 decimal places, e.g.
  `4876.7861771058315` → `4876.786177`,
  `1879.4839889103655` → `1879.483989`.
- `median_cnt` values lost the trailing `.0` (`4844.0` → `4844`); the numeric
  value is unchanged.
- Maximum absolute difference `2.86e-07`; maximum relative difference
  `1.58e-10`. `n`, `status` and `note` are unchanged.

### `headline.csv`

- The three float `value` cells were rounded to 6 decimal places, e.g.
  `-3073.5004628201173` → `-3073.500463`,
  `4876.7861771058315` → `4876.786177`.
- Maximum absolute difference `2.86e-07`; maximum relative difference
  `1.58e-10`.
- The day counts are **unchanged**: the raw CSV has `463` and `21` in both the
  original and the current file. The `463.000000` / `21.000000` seen in an
  inspection command was a pandas float display, not the CSV content.

### `coefficients.csv`

- All 25 rows × 7 numeric/boolean fields changed: 175 cells.
- Numeric fields were re-rendered at variable precision, with scientific notation
  for small p-values, e.g.
  `1561.815473672896` → `1561.815474`,
  `-456.04890013471885` → `-456.0489001`,
  `3.7292978033968504e-08` → `3.73E-08`.
- Booleans changed case: `False` / `True` → `FALSE` / `TRUE`.
- Text fields (`term`, `ci_basis`, `note`) are unchanged.
- Maximum relative differences: `estimate` `3.78e-10`, `std_err_hac` `4.65e-10`,
  `statistic` `3.73e-10`, `ci_95_low` `3.87e-10`, `ci_95_high` `2.60e-10`.
  `p_value` reaches `3.40e-03` relative (0.34%) because the smallest p-values were
  kept to only three significant figures; the largest absolute p-value difference
  is `3.75e-08`.

### Numerical or formatting only?

**Not formatting only.** The stored numbers were rounded, so precision beyond the
displayed digits is lost. However, no value changed beyond rounding: every
current value equals the original rounded to the digits shown, and at 6 decimal
places the tables agree with the recorded results. The day counts, row counts,
labels and notes are unchanged.

---

## 3. Were `progress.md`, `choices_workflow.md` or the instruction/plan snapshots overwritten?

**No — not by Step 17, and not by the 00:00 rewrite.**

Recorded Step 17 actions:

- At 20:43:30, `Test-Path progress.md` returned `False`; `choices_workflow.md`
  and the two snapshots were absent from the evidence listing. They did not exist
  at that point.
- At 20:44:10, `Copy-Item` created `evidence/instructions_before_workflow.md` and
  `evidence/plan_before_workflow.md`; both hashes matched their then-current
  sources.
- At 20:44:38, `prompts/session_log.md` was created.
- At 20:45:08, `evidence/choices_workflow.md` was created.
- At 20:45:18, `progress.md` was created with "Step 18" as the next action.
- The only Step 17 shell calls were `Get-ChildItem`, `Test-Path`, `Get-FileHash`,
  `Copy-Item` and `Get-Item`. No Python or `to_csv` command ran.

The three CSVs were created later, at 21:09–21:13, so Step 17 could not have
rewritten them. The 00:00 event touched only `manual_checks.xlsx` and the three
CSVs; `progress.md`, `choices_workflow.md` and both snapshots have later mtimes
from normal documentation edits, not the 00:00 window.

Two qualifications:

1. The instruction/plan snapshots were created at 20:44:37, **after** workflow
   steps 1–4 had already run (20:06–20:16). `plan.md` itself was last modified at
   20:35:50, also after the workflow. The copies match the sources as they stood
   at 20:44:37, but they are not pre-workflow snapshots and may not reflect the
   plan as it stood when the workflow ran, despite their filenames. The files are
   preserved unchanged; the limitation is recorded in
   `evidence/SNAPSHOT_LIMITATION.md`.
2. The 20:45:32 read-only verification call stayed pending for 196.7 minutes and
   completed at 00:02:14. Its output reflects the state at 00:02:14, so it must
   not be used to date file creation. It is read-only and ran after the rewrite,
   so it is not the cause.

---

## 4. Cause of the 00:00 rewrite

**Confirmed facts:**

- Only four files were modified in the 23:59–00:01:30 window:
  `results/checks/manual_checks.xlsx` at 00:00:11, `headline.csv` at 00:00:18,
  `coefficients.csv` at 00:00:25 and `weather_summary.csv` at 00:00:35.
- `results/workflow/manifest.csv` was not modified (last write 23:36:21).
- `data/raw/day.csv` (`a6bcf826…a18be`) and
  `data/derived/workflow_daily.csv` (`75c2c56f…cf19dc`) were not modified.
- No agent tool call is recorded in the 00:00:18–00:00:35 window.
- The only pending agent call was read-only and completed at 00:02:14, after the
  rewrite.
- The current CSVs carry a spreadsheet-save signature: CRLF line endings,
  uppercase `TRUE`/`FALSE`, and General-format variable precision/scientific
  notation. Python/pandas would normally write LF and `True`/`False`.

**Unproven / unknown:**

- The actor and the exact action that rewrote the three CSVs are not recorded.
- The 7-second gap between the `manual_checks.xlsx` save (00:00:11) and the first
  CSV rewrite (00:00:18), followed by the other two CSVs (00:00:25, 00:00:35), is
  **consistent with** a manual spreadsheet save of the three CSVs. It is not
  proof, and Excel is not established as the cause.
- No original bytes were deleted: the pre-rewrite content is preserved in the
  recorded tool output and reconstructed under `evidence/concern11/`.

**Conclusion:** the cause remains **unknown/unproven**. The rewrite was not an
agent action recorded in the execution log, and it was not Step 17.

---

## 5. Repair performed

Approved by Karlo and executed on 2026-12-03 at about 16:25 local.

1. **Preservation confirmed before overwriting.** The three rewritten files
   matched their preserved copies in `evidence/concern11/` and in
   `evidence/concern11/current_state_2026-12-03_1610/` byte-for-byte
   (`eb55bf08…`, `dfd41dbd…`, `3b2abd86…`).
2. **Restored** `weather_summary.csv`, `headline.csv` and `coefficients.csv` from
   `evidence/concern11/reconstructed_from_logs/`. The restored files are 401,
   653 and 4067 bytes, with LF line endings, and hash to `bb4f25b3…37ed`,
   `791b627a…f47e` and `e2644867…01ea`.
3. **No analysis was re-run** and `results/workflow/manifest.csv` was **not**
   regenerated.
4. **Verification passed.** All 11 manifest entries match their files (0
   mismatches). `data/raw/day.csv` is still `a6bcf826…a18be` and
   `data/derived/workflow_daily.csv` is still `75c2c56f…cf19dc`.
   Full output: `evidence/concern11/repair_verification.txt`.

**What the incident cost.** The interim files lost stored precision through
rounding: `weather_summary.csv` and `headline.csv` to 6 decimal places,
`coefficients.csv` to variable spreadsheet-style precision (down to three
significant figures for the smallest p-values). No reported count, mean,
coefficient, standard error or interval changed beyond that rounding, and the
exact originals were recovered and restored. The cause of the 00:00 rewrite
remains **unproven**; no agent action or other log entry records it.

---

## Evidence index

- `evidence/concern11/comparison.txt` — full cell-level diff and numeric summary.
- `evidence/concern11/reconstructed_from_logs/` — the three reconstructed files.
- `evidence/concern11/reconstructed_from_logs/reconstruction_ledger.csv` —
  source, bytes, hashes, line endings, manifest match.
- `evidence/concern11/scripts/build_concern11_evidence.py` — produced the ledger
  and comparison.
- `evidence/concern11/hash_ledger.csv` — preserved paths and hashes of the
  affected current files.
- `evidence/concern11/current_state_2026-12-03_1610/` — current-state copies and
  `preservation_ledger.csv`.
