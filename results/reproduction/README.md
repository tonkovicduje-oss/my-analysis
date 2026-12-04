# Reproduction check outputs

Step 25 of Karlo's instructions: re-run both analyses in a clean, separate
folder and compare the regenerated files with the saved originals. Produced by
`src/reproduction/01_compare.py`.

**Start here:** `reproduction_report.md`, then `summary.csv`.

## What was done

1. A new empty folder was created outside the project
   (`C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04`) and
   populated with `pyproject.toml`, `uv.lock`, `.python-version`, `README.md`,
   `src/`, `data/raw/day.csv`, `data/raw/Readme.txt` and
   `results/raw_file_hash.txt` only. No completed result was copied in.
2. `uv` built a fresh virtual environment there from the lockfile.
3. The five documented commands were run in order: the four supervised steps
   and `src/autonomous/run_all.py`.
4. Every regenerated file was compared with its original by SHA-256, and text,
   CSV and PNG files were also compared by content.

## Files

| File | Contents |
|---|---|
| reproduction_report.md | Main narrative: clean-folder setup, commands, matches, differences, manifests, unchanged-original proof. |
| summary.csv | Headline counts, including `different = 0`. |
| file_comparison.csv | Every compared file with original/reproduced size, SHA-256 and a classification. |
| csv_value_comparison.csv | Cell-level check for every substantive CSV. |
| text_comparison.csv | Raw and normalized diff-line counts for every text file. |
| image_comparison.csv | Size and pixel equality for every PNG. |
| manifest_comparison.csv | Per-entry manifest hash comparison across the three run manifests. |
| unmanifested_files.csv | Files under `results/autonomous/` that `artifacts_manifest.csv` does not list. |
| originals_unchanged.csv | Recorded-vs-current hashes proving the original project was not modified. |
| run_log.md | Commands, timestamps, environment and assertions. |

## Key findings

- 53 files compared: 26 byte-identical, 19 differ only in timestamps or
  absolute paths, 2 differ only in the artifact count, 3 are run manifests,
  3 are hand-written documents no script produces, and 0 are unexplained.
- All 18 substantive CSV result files and all 8 PNG figures are byte-identical
  to the originals, including the derived data file and every coefficient table.
- The crude gap (`-3073.5004628201173`) and all 25 model terms reproduce
  exactly.
- The original project is unchanged: 85 of 86 checked hashes match. The one
  exception is the known pre-existing `logs/07_final_verify.log` mismatch, which
  was documented before this check.
- Two pre-existing issues are reproduced rather than repaired: the wrong
  finite-sample-correction prose in the autonomous run, and the run-order
  behaviour that leaves `logs/07_final_verify.log` outside its own artifact
  inventory.
- Four files under `results/autonomous/` are not listed in
  `artifacts_manifest.csv` (`artifacts_manifest.csv`, `environment.csv`,
  `final_verification.md`, `run_manifest.csv`), so that manifest never covered
  their hashes.

## Non-goals

No original file was modified, deleted or regenerated in place. No analysis was
refitted in the project. The clean run used its own folder and its own virtual
environment.

## Reproduce

```powershell
uv run python src/reproduction/01_compare.py --repro-root <clean-folder> --overwrite
```

`--overwrite` is needed only to regenerate these outputs; it never touches
either original run.
