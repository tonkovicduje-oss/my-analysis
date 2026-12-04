# Final verification - autonomous run

Produced by `src/autonomous/07_final_verify.py` at 2026-12-03T15:53:58Z.

## Raw-data hash at completion

| Field | Value |
|---|---|
| Recomputed SHA-256 | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` |
| Pinned SHA-256 | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` |
| SHA-256 match | yes |
| Recomputed size (bytes) | 57,569 |
| Pinned size (bytes) | 57,569 |
| Size match | yes |
| Same hash recorded at start of run | yes |
| **Status** | **PASS** |

The input file was opened read-only for this check; `data/raw/` was not
modified at any point.

## Artifact inventory

37 files hashed into `results/autonomous/artifacts_manifest.csv`.
The manifest itself, this file, `run_manifest.csv` and `environment.csv` are
excluded from their own inventory.

## Scope note

This run covers design checks, the crude contrast, the single adjusted OLS
specification with HAC(maxlags = 7) errors, diagnostics and descriptive
figures. It does not compare against any other implementation; that is a
separate step.

