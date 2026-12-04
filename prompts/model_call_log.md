# Model metadata and call log

## Available model metadata (recorded, not inferred)

| Field | Value |
|---|---|
| Display name | DeepSeek V4.1 Flash Free |
| Provider ID | `opencode` |
| Model ID | `deepseek-v4.1-flash-free` |
| Version string | Not separately exposed by the harness |
| Agent / mode | OpenCode coding agent; Plan mode for Prompts 1–2, then unrestricted for Prompt 3 |

The three values are reproduced exactly as exposed by the session configuration.
No build number, parameter count, context length or release date was available,
so none is asserted here. "V4.1" is part of the display name and is not evidence
of a separately versioned build.

## Calls in this session

| # | Date | Prompt | Output location | Tools used |
|---|---|---|---|---|
| 1 | 2026-12-02 | `prompts/2026-12-02_prompts.md` § Prompt 1 | Same conversation; exploratory only (interrupted before completion) | `read`, `glob`, `shell` |
| 2 | 2026-12-02 | `prompts/2026-12-02_prompts.md` § Prompt 2 | `prompts/2026-12-02_output_audit_report.md` | `read`, `glob`, `shell`, `webfetch` |
| 3 | 2026-12-02 | `prompts/2026-12-02_prompts.md` § Prompt 3 | This file set (`results/`, `src/`, `data/README.md`, `prompts/`, `evidence/`) | `read`, `write`, `edit`, `shell`, `webfetch` |
| 4 | 2026-12-02 | § Prompt 4 (step 1; text not preserved) | `src/workflow/01_prepare.py`; `data/derived/workflow_daily.csv`; `results/workflow/prepare_log.md` | `write`, `edit`, `shell`, `read` |
| 5 | 2026-12-02 | § Prompt 5 (step 2; text not preserved) | `src/workflow/_manifest.py`; `src/workflow/02_describe.py`; `weather_summary.csv`; `headline.csv`; `manifest.csv` | `write`, `edit`, `shell` |
| 6 | 2026-12-02 | § Prompt 6 | `src/workflow/03_model.py`; `coefficients.csv`; `model_summary.txt`; `diagnostics.md`; 2 residual PNGs; `manifest.csv` | `write`, `edit`, `shell`, `read` |
| 7 | 2026-12-02 | § Prompt 7 | `src/workflow/04_plot.py`; `weather_means.png`; `daily_rentals.png`; `manifest.csv` | `write`, `edit`, `shell`, `read` |
| 8 | 2026-12-02 | § Prompt 8 | `progress.md`; appended records in `prompts/` and `evidence/` | `read`, `write`, `edit`, `shell` |
| 9 | 2026-12-02 | § Prompt 9 | `mistakes.md` (8 entries); `progress.md` pointer | `read`, `shell`, `write`, `edit` |
| 10 | 2026-12-02 | § Prompt 10 | `mistakes.md` entry 9 and summary row | `read`, `shell`, `edit` |
| 11 | 2026-12-03 | `prompts/2026-12-03_prompts.md` § Prompt 11 | `progress.md`; `prompts/` and `evidence/` archive files | `read`, `shell`, `write`, `edit` |
| 12 | 2026-12-03 | `prompts/2026-12-03_prompts.md` § Prompt 12 | `progress.md`; `prompts/2026-12-03_responses.md`; `evidence/2026-12-03_tool_evidence.md` | `read`, `shell`, `write`, `edit` |

Model used for all twelve calls: **DeepSeek V4.1 Flash Free** (`opencode` /
`deepseek-v4.1-flash-free`).

Call 1 was interrupted by the user before it produced findings, so no output
artefact exists for it.

## Data sent to the model

Only `AGENTS.md`, `data/raw/Readme.txt`, `data/README.md`, `plan.md`,
`pyproject.toml`, `README.md`, `opencode.jsonc`, the header and first rows of
`data/raw/day.csv`, and one public UCI dataset page were read. No personal data
was sent to a hosted model.

For calls 4–7 the agent also read the full derived daily file (731 rows of daily
bike-rental counts and weather covariates), its own summary and coefficient
tables, and the two diagnostic PNGs. These are aggregate daily counts from the
public UCI bike-sharing dataset; no personal data is present. Call 8 read the
workflow logs and `verification.md` read-only; it produced no analysis.

Calls 9–11 read the error log, the workflow logs, `plan.md` §10 and the saved
prompts; they produced documentation only and no new data was sent to the model.
