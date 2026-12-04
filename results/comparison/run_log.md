# Comparison run log

- First script started (UTC): `2026-12-04T19:53:09Z`
- First script finished (UTC): `2026-12-04T19:53:10Z`
- Second script started (UTC): `2026-12-04T20:11:59Z`
- Second script finished (UTC): `2026-12-04T20:11:59Z`
- Working directory: `C:\Users\Karlo\my-analysis`
- The comparison began on 2026-12-03 and was interrupted by the provider free-usage limit; the script timestamps above are the final rerun on 2026-12-04.

## Commands

```powershell
uv run python src/comparison/01_compare.py --overwrite
uv run python src/comparison/02_write_documents.py --overwrite
```

## Environment

| Component | Version |
|---|---|
| first_script_started_utc | 2026-12-04T19:53:09Z |
| first_script_finished_utc | 2026-12-04T19:53:10Z |
| python | 3.15.2 (main, Dec  1 2026, 16:00:09) [MSC v.1952 64 bit (AMD64)] |
| pandas | 3.1.2 |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| statsmodels | 0.15.0 |
| platform | Windows-11-10.0.26200-SP0 |
| executable | C:\Users\Karlo\my-analysis\.venv\Scripts\python.exe |
| cwd | C:\Users\Karlo\my-analysis |
| uv | uv 0.13.12 (093e301bd 2026-12-01 x86_64-pc-windows-msvc) |
| workflow_prepare_validations | 32 |
| autonomous_design_checks | 35 |
| autonomous_contrast_checks | 5 |
| workflow_manifest_entries | 11 |
| autonomous_artifact_entries | 37 |

## Inputs and assertions

- Raw input SHA-256: `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be`
- The raw and derived inputs were hashed before and after the comparison; all tracked hashes match (`hashes_before_after.csv`).
- 25 coefficient terms were aligned by name; 25 matched exactly on all six stored fields.
- 57 manifest references were checked; 2 mismatched, both the same `logs/07_final_verify.log` file.
- 23 diagnostics were compared; 0 were classified different.

## Session continuity and model metadata

- Comparison session: `Comparison & Review` (`ses_dc35990bbffenyjxSHiT7uaptN`).
- Available model identifiers: **DeepSeek V4.1 Flash Free**, provider `opencode`, model ID `deepseek-v4.1-flash-free`, variant `default`. No build or version string is exposed; none is asserted.
- The project's only recorded model switch is in the `Project Setup` session (`ses_dc807af1affecR3SEGOB5t2A4E`) at 2026-12-02T18:17:13.731Z: `big-pickle` -> `deepseek-v4.1-flash-free`, both provider `opencode`, immediately before the first project prompt. It predates both completed runs, so it is not a difference between them.
- The comparison was interrupted by `provider.free-limit` errors at 2026-12-03T16:34:51Z, 2026-12-03T16:45:56Z and 2026-12-03T20:45:03Z. The resumed work records the same model ID; no different model ID is asserted.
- Details: `prompts/model_call_log_comparison.md`; prompts: `prompts/comparison_prompts.md`; responses: `prompts/comparison_responses.md`.

## Explicit scope statements

- No model was fitted or refitted.
- No observation was removed, trimmed, imputed or reweighted.
- No predictor, reference category, lag window or covariance setting was changed.
- No file in `results/workflow/`, `results/autonomous/`, `data/raw/` or `data/derived/` was modified.
- The one manifest mismatch was recorded, not repaired.
- The six claims are user-supplied chat excerpts, not saved result text.

The comparison scripts read saved files only and write only under `results/comparison/`. The choice log (`evidence/choices_comparison.md`) and the comparison session logs (`prompts/`) are separate records written outside that directory.
