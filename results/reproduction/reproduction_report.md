# Reproduction check (Step 25)

**Checked (UTC):** 2026-12-04T20:36:11Z
**Original project:** `C:\Users\Karlo\my-analysis`
**Clean reproduction folder:** `C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04`
**Produced by:** `src/reproduction/01_compare.py`

No project file defines a "Step 25"; the number is Karlo's and is recorded
verbatim. This report covers the reproduction check described in the
instruction: re-run the documented analysis commands in a clean, separate
folder and compare the regenerated results with the saved originals.

## How the clean folder was created

A new empty folder was made outside the project and populated with a copy of
the inputs and code only:

```powershell
$repro = "C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04"
New-Item -ItemType Directory -Path $repro | Out-Null
Copy-Item pyproject.toml, uv.lock, .python-version, README.md -Destination $repro
Copy-Item src -Destination $repro -Recurse
New-Item -ItemType Directory -Path "$repro\data\raw" -Force | Out-Null
Copy-Item data\raw\day.csv, data\raw\Readme.txt -Destination "$repro\data\raw"
New-Item -ItemType Directory -Path "$repro\results" -Force | Out-Null
Copy-Item results\raw_file_hash.txt -Destination "$repro\results"
```

No file from `results/workflow/`, `results/autonomous/`, `data/derived/`,
`results/comparison/` or the analysis scripts' existing outputs was copied in,
so nothing from the completed runs could be reused. `src/reproduction/` is the
comparison code and was deliberately left out of the clean folder; it is not
part of either analysed run.

## Commands run in the clean folder

```powershell
uv run python src/workflow/01_prepare.py
uv run python src/workflow/02_describe.py
uv run python src/workflow/03_model.py
uv run python src/workflow/04_plot.py
uv run python src/autonomous/run_all.py
```

`uv` was invoked by its full path (`C:\Users\Karlo\.local\bin\uv.exe`).
`uv` created a fresh virtual environment in the clean folder from `uv.lock`;
the original project's `.venv` was not used or modified.

## Result

| Category | Files |
|---|---:|
| Files compared | 53 |
| Byte-identical | 26 |
| Metadata-only differences | 19 |
| Expected clean-run difference | 2 |
| Manifests reviewed separately | 3 |
| Not script-generated | 3 |
| Unexplained differences | 0 |

These categories partition the 53 compared files. The
byte-identical set contains 18 of
18 substantive CSV result files and
8 of 8 PNG figures. No numeric result
differed.

## What matched exactly

- `data/derived/workflow_daily.csv` - identical SHA-256
  (`75c2c56f...`), 731 rows, 16 columns.
- All workflow tables and figures: `weather_summary.csv`, `headline.csv`,
  `coefficients.csv`, `weather_means.png`, `daily_rentals.png`,
  `residuals_vs_fitted.png`, `residuals_vs_date.png`.
- All autonomous data tables: `checks.csv`, `checks_contrast.csv`,
  `coefficients.csv`, `design_matrix_summary.csv`, `diagnostics_summary.csv`,
  `holiday_weekday.csv`, `influence_top.csv`, `primary_contrast.csv`,
  `thin_cells.csv`, `weathersit_coefficients.csv`, `weathersit_counts.csv`,
  `weathersit_crosstabs.csv`, and both `figures/plot_data_*.csv` files.
- All 8 PNG figures are byte-identical: the two supervised
  figures and the six autonomous figures.
- The raw input hash gate passed in both runs:
  `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be`.

## Differences found

| Kind | Files | Detail |
|---|---|---|
| Metadata only | 9 files: `results/autonomous/adjusted_model_autonomous.md`, `results/autonomous/design_checks.md`, `results/autonomous/diagnostics_autonomous.md`, `results/autonomous/figures.md`, `results/autonomous/input_manifest.md`, `results/autonomous/primary_contrast.md`, `results/autonomous/self_check.md`, `results/workflow/diagnostics.md`, `results/workflow/prepare_log.md` | 5 raw diff lines; equal after masking timestamps and absolute paths. |
| Metadata only | `results/autonomous/environment.csv` | Only the absolute path of the virtual-environment executable differs. |
| Metadata only | 5 files: `results/autonomous/logs/00_hash_gate.log`, `results/autonomous/logs/02_primary_contrast.log`, `results/autonomous/logs/03_adjusted_model.log`, `results/autonomous/logs/05_cross_check.log`, `results/autonomous/logs/06_plots.log` | 7 raw diff lines; equal after masking timestamps and absolute paths. |
| Metadata only | 4 files: `results/autonomous/logs/01_design_checks.log`, `results/autonomous/logs/04_diagnostics.log`, `results/autonomous/model_fit.txt`, `results/workflow/model_summary.txt` | 10 raw diff lines; equal after masking timestamps and absolute paths. |
| Clean-run difference | `results/autonomous/final_verification.md` | 8 raw diff lines; only the artifact count differs (clean run has no prior 07 log and no hand-written docs). |
| Clean-run difference | `results/autonomous/logs/07_final_verify.log` | 10 raw diff lines; only the artifact count differs (clean run has no prior 07 log and no hand-written docs). |
| Run manifest | 3 files: `results/autonomous/artifacts_manifest.csv`, `results/autonomous/run_manifest.csv`, `results/workflow/manifest.csv` | Run manifest; differences are expected run metadata. See manifest_comparison.csv. |

The metadata-only differences are the run timestamp, the absolute virtual-
environment path, and the date/time lines printed by statsmodels. None changes
a count, estimate, standard error, interval, diagnostic or figure.

The expected clean-run difference is the artifact count in
`final_verification.md` and `logs/07_final_verify.log`: the original inventory
lists 37 artifacts, the clean first run lists 33. The three hand-written
documentation files (`implementation_choices.md`, `model_call_log.md`,
`README.md`) are not produced by any script, and the current
`logs/07_final_verify.log` is written by `run_all.py` after
`07_final_verify.py` hashes the folder. This is the same run-order behaviour
recorded in the comparison's D-009 finding; the reproduction reproduces it
rather than repairing it.

## Manifests

- 56 manifest entries were reviewed across the
  three run manifests; see `manifest_comparison.csv`.
- Of these, 48 carry a SHA-256 and
  44 appear in both the original and the
  reproduction.
- Original manifest self-consistency: 47
  of 48 hash-bearing entries match their
  current file.
- Reproduced manifest self-consistency: 44
  of 44 common hash-bearing entries match their
  current file.
- Recorded hashes equal between original and reproduction:
  26 of
  44 common entries.

The 18
entries whose recorded hashes differ are all text files that embed a run
timestamp or an absolute path (`prepare_log.md`, `model_summary.txt`,
`diagnostics.md`, the autonomous Markdown reports and logs, and
`model_fit.txt`). Their numeric content is unchanged. The known
`logs/07_final_verify.log` mismatch is pre-existing and is not caused by this
reproduction.

4 files under `results/autonomous/` are
not listed in `artifacts_manifest.csv` at all, so that manifest does not cover
their hashes: see `unmanifested_files.csv`. They were still compared directly
by this check. This is a pre-existing gap in the autonomous manifest, not a
difference introduced by the reproduction.

## Known issues reproduced, not repaired

- The autonomous prose still says the HAC finite-sample correction is on, while
  the computation is uncorrected HAC. The reproduction is faithful to the
  code, so the error is reproduced. It is documented in
  `results/comparison/documentation_issues.csv` (D-001 to D-004).
- On a clean run the 07 final-verify log is not in its own artifact inventory,
  so the original 37-file inventory and the clean 33-file inventory differ by
  four files: the three hand-written documents and the current 07 log.
- The three hand-written autonomous documents are not script outputs and were
  not regenerated.

## Original project unchanged

- 86 original files were checked against their
  recorded hashes; 85 match.
- 1 known pre-existing mismatch remains
  (`results/autonomous/logs/07_final_verify.log`), already documented before
  this reproduction.
- No file under `data/raw/`, `results/workflow/`, `results/autonomous/` or
  `data/derived/` was written by the reproduction. The clean run used its own
  folder and its own virtual environment.

## Files produced

| File | Contents |
|---|---|
| `reproduction_report.md` | This report. |
| `summary.csv` | Headline counts. |
| `file_comparison.csv` | Every compared file with both SHA-256 values and classification. |
| `csv_value_comparison.csv` | Cell-level check for every substantive CSV. |
| `text_comparison.csv` | Raw and normalized diff-line counts for text files. |
| `image_comparison.csv` | Pixel check for every PNG. |
| `manifest_comparison.csv` | Per-entry manifest hash comparison. |
| `unmanifested_files.csv` | Files under `results/autonomous/` that its manifest does not list. |
| `originals_unchanged.csv` | Recorded-vs-current hashes for the original project. |

## What Karlo should check

1. Open `results/reproduction/summary.csv` and confirm `different = 0`.
2. Open `results/reproduction/file_comparison.csv` and inspect the rows whose
   classification is not `byte_identical`; each has an explanation.
3. Confirm `results/reproduction/originals_unchanged.csv` shows the original
   files still match their recorded hashes (the 07 log is the known exception).
4. Optionally re-run the same five commands in a fresh folder and compare
   `results/reproduction/file_comparison.csv`; the classifications should be
   the same, though timestamps and paths will differ again.
5. The clean folder `C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04` is under the OS temporary directory and can
   be deleted once this check is accepted. All original results remain in
   `results/workflow/` and `results/autonomous/`.
