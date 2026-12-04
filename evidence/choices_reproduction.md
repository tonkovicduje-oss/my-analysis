# Choices reproduction

Reproduction-specific decisions for Step 25, recorded separately from
`evidence/choices_comparison.md` and `evidence/choices_workflow.md`. Neither of
those files is altered.

## How to use this file

- One record per reproduction choice. No choice here changes either completed
  run or any earlier record.
- `approved` means the choice is in force for the reproduction check.
- Every quantitative statement points to a file under `results/reproduction/`
  and names the script that produced it.

## Choice index

| Id | Date | Session | Short title | Status | Supersedes |
|---|---|---|---|---|---|
| RC-001 | 2026-12-04 | Step 25 reproduction | Interpret "Step 25" as the clean-folder reproduction check | approved | - |
| RC-002 | 2026-12-04 | Step 25 reproduction | Copy inputs and code only; never copy a completed result | approved | - |
| RC-003 | 2026-12-04 | Step 25 reproduction | Run the documented commands unchanged, in order | approved | - |
| RC-004 | 2026-12-04 | Step 25 reproduction | Compare by SHA-256 first, then by content | approved | - |
| RC-005 | 2026-12-04 | Step 25 reproduction | Classify differences; never repair them | approved | - |
| RC-006 | 2026-12-04 | Step 25 reproduction | Treat timestamps and absolute paths as metadata, and show what was masked | approved | - |
| RC-007 | 2026-12-04 | Step 25 reproduction | Verify the originals are unchanged, including copied source files | approved | - |
| RC-008 | 2026-12-04 | Step 25 reproduction | Keep the reproduction outputs separate from both runs | approved | - |
| RC-009 | 2026-12-04 | Step 25 reproduction | Report files that no manifest covers | approved | - |

---

## RC-001 - Interpretation of "Step 25"

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Treat "the reproduction check" as: re-run the documented analysis
commands in a clean, separate folder and compare the regenerated results with
the saved originals.

**Reason.** No project file defines a "Step 25" or a clean-folder procedure.
`plan.md` sections 10 to 12 give execution steps, verification and environment,
and both `results/workflow/README.md` and `results/autonomous/README.md` name
the entry-point commands, but neither describes a reproduction. The user's own
wording was therefore used.

**Evidence.** `results/reproduction/reproduction_report.md`, produced by
`src/reproduction/01_compare.py`, records the assumption verbatim.

## RC-002 - Copy inputs and code only

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** The clean folder received only `pyproject.toml`, `uv.lock`,
`.python-version`, `README.md`, `src/`, `data/raw/day.csv`,
`data/raw/Readme.txt` and `results/raw_file_hash.txt`. No file from
`results/workflow/`, `results/autonomous/`, `data/derived/` or
`results/comparison/` was copied.

**Reason.** If any prior output were present, the run could silently reuse it
instead of recomputing. Excluding them makes every compared output a product of
the clean run.

**Evidence.** The exact copy commands are in
`results/reproduction/reproduction_report.md` and
`results/reproduction/run_log.md`.

## RC-003 - Run the documented commands unchanged

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Run `01_prepare.py`, `02_describe.py`, `03_model.py`,
`04_plot.py` and `src/autonomous/run_all.py` with no edits, no extra flags and
no reordering. Invoke `uv` by its full path because it is not on `PATH` in this
environment.

**Reason.** A reproduction that edits the code does not test the code that
produced the saved results.

**Evidence.** `results/reproduction/run_log.md` lists the commands and their
outcomes.

## RC-004 - Compare by hash, then by content

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Compare every file by SHA-256 and size. For files that differ,
also compare CSV cells, PNG pixels and normalized text.

**Reason.** Equal hashes prove equality; unequal hashes do not by themselves
prove a substantive difference, because most reports embed a run timestamp or
an absolute path.

**Evidence.** `results/reproduction/file_comparison.csv`,
`csv_value_comparison.csv`, `text_comparison.csv` and `image_comparison.csv`.

## RC-005 - Classify differences, never repair them

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Assign each file exactly one class: `byte_identical`,
`metadata_only`, `expected_clean_run_difference`, `manifest_reviewed`,
`not_script_generated`, `missing` or `different`. Do not edit any regenerated
file to make it match.

**Reason.** Editing a regenerated file would destroy the evidence the check is
meant to produce. Pre-existing defects are reproduced and reported.

**Evidence.** `results/reproduction/summary.csv` and
`file_comparison.csv`.

## RC-006 - Timestamps and paths are metadata, and the masking is shown

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** For text files, mask ISO timestamps, long-form dates, clock times
and the two absolute root paths before deciding whether two files are equal.
Report both the raw diff-line count and the normalized count, so a reader can
see how much was masked.

**Reason.** The runs were made on different dates and in different folders.
Hiding that fact would overstate the difference; hiding it without disclosure
would understate the check.

**Evidence.** `results/reproduction/text_comparison.csv` gives both counts for
every text file. Spot checks of `model_fit.txt`, `prepare_log.md`,
`design_checks.md`, `environment.csv`, `final_verification.md` and
`logs/01_design_checks.log` show that every masked line is a timestamp or a
path.

## RC-007 - Verify the originals are unchanged

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Check the current hash of every original file named by a manifest
or by the comparison's before/after record. Also check every source and
configuration file that was copied into the clean folder against its original.

**Reason.** The check must show that the reproduction did not alter the
evidence it compares against, including by a stray write from the project
directory.

**Evidence.** `results/reproduction/originals_unchanged.csv`: 86 files checked,
85 match, 1 known pre-existing mismatch.

## RC-008 - Keep the outputs separate

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Write comparison code to `src/reproduction/` and all outputs to
`results/reproduction/`. Do not write into `results/workflow/`,
`results/autonomous/`, `results/comparison/`, `data/raw/` or `data/derived/`.

**Reason.** Earlier evidence stays intact and the new files are easy to find.

**Evidence.** `results/reproduction/README.md` and the assertions in
`run_log.md`.

## RC-009 - Report files that no manifest covers

- **Date:** 2026-12-04
- **Session:** Step 25 reproduction
- **Status:** approved

**Decision.** Compare every file under `results/workflow/` and
`results/autonomous/`, including files the run manifests do not list, and
report those unlisted files separately.

**Reason.** The comparison phase found that some files were referenced by only
one manifest. Extending the check to unlisted files avoids assuming a manifest
is complete.

**Evidence.** `results/reproduction/unmanifested_files.csv` lists 4 files under
`results/autonomous/` that `artifacts_manifest.csv` does not cover.
