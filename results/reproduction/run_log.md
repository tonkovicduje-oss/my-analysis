# Reproduction run log

- Report generated (UTC): 2026-12-04T20:36:11Z
- Original project: `C:\Users\Karlo\my-analysis`
- Clean folder: `C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04`
- Comparison script: `src/reproduction/01_compare.py`

## Clean-folder creation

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

No existing result was copied into the clean folder.

## Commands executed in the clean folder

```powershell
C:\Users\Karlo\.local\bin\uv.exe run python src/workflow/01_prepare.py
C:\Users\Karlo\.local\bin\uv.exe run python src/workflow/02_describe.py
C:\Users\Karlo\.local\bin\uv.exe run python src/workflow/03_model.py
C:\Users\Karlo\.local\bin\uv.exe run python src/workflow/04_plot.py
C:\Users\Karlo\.local\bin\uv.exe run python src/autonomous/run_all.py
C:\Users\Karlo\.local\bin\uv.exe run python src/reproduction/01_compare.py --repro-root "C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04"
```

## Outcomes

All values below are read from the clean folder's own files, not from console
output.

- Supervised workflow: 4 scripts completed; `results/workflow/manifest.csv` in
  the clean folder lists 11 outputs.
- Derived data: `data/derived/workflow_daily.csv` SHA-256
  `75c2c56f116c...`, 731 rows.
- Unadjusted headline: `-3073.5004628201173` rentals/day
  (`results/workflow/headline.csv`).
- Adjusted model: n = 731, k = 25, residual df = 706
  (`results/workflow/model_summary.txt`).
- Autonomous pipeline: 8 scripts, all exit code 0
  (`results/autonomous/run_manifest.csv`).
- Comparison: 53 files compared;
  0 unexplained differences.

## Environment (from the clean run)

| Component | Version |
|---|---|
| Python | 3.15.2 |
| statsmodels | 0.15.0 |
| numpy | 2.5.5 |
| pandas | 3.1.2 |
| scipy | 1.18.1 |
| matplotlib | 3.11.2 |
| uv | 0.13.12 |
| Platform | Windows-11-10.0.26200-SP0 |
| Model (recorded by the run) | DeepSeek V4.1 Flash Free, `opencode/deepseek-v4.1-flash-free` |

The model name and ID above are reproduced from the clean run's
`results/autonomous/environment.csv`. No build version is exposed by the
harness, so none is asserted.

## Assertions

- The clean run wrote only inside `C:\Users\Karlo\AppData\Local\Temp\opencode\repro_step25_2026-12-04`.
- No original project file was written or deleted.
- The comparison script read the original project read-only.
