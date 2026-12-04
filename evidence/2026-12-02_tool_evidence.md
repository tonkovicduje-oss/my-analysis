# Tool evidence log — 2026-12-02

Every tool call that produced evidence, with its purpose and the key result.
Console output for the audit run is in `evidence/2026-12-02_audit_stdout.txt`;
environment in `evidence/2026-12-02_environment.txt`.

| # | Tool | Purpose | Key result |
|---|---|---|---|
| 1 | `read` | Read `AGENTS.md` | Project rules captured (raw immutability, `results/` provenance, `uv run`) |
| 2 | `glob` `**/*` | Enumerate repo | 12 files; no `day.csv` in the result set |
| 3 | `read` | Read `data/raw/Readme.txt` | Full variable list and licence/citation text |
| 4 | `read` | Read `data/README.md`, `plan.md` | Both 0 bytes — no plan or data README existed |
| 5 | `shell` | List `data/raw/` | `hour.csv` (1,156,736 B) + `Readme.txt` (5,607 B) |
| 6 | `read` | Read `mistakes.md` | 0 bytes |
| 7 | `read` | Read `pyproject.toml`, `README.md` | deps: pandas ≥3.1.2, matplotlib, statsmodels; Python ≥3.15 |
| 8 | `glob` `**/day.csv` | Confirm file presence | `data/raw/day.csv` found (57,569 B) |
| 9 | `shell` | Re-list `data/raw/` | `hour.csv` now absent; `day.csv` present |
| 10 | `shell` | Locate `uv` | `C:\Users\Karlo\.local\bin\uv.exe`; `uv` not on PATH |
| 11 | `shell` | `uv --version` + pandas import | Interrupted by user mid-run |
| 12 | `shell` | Recursive listing of `data/raw/` | Only `day.csv` + `Readme.txt` |
| 13 | `shell` | Inline read-only audit (pandas) | Shape 731×16, 0 missing, 0 dupes, `cnt` identity holds |
| 14 | `shell` | Season/weekday cross-checks | `weekday` 0=Sunday (0 mismatches); season blocks printed |
| 15 | `shell` | Season boundary dates | Bound to 21 Mar / 20 Jun / 21 Jun / 22 Sep / 23 Sep / 20 Dec |
| 16 | `webfetch` | UCI dataset page | CC BY 4.0 confirmed; upstream `season` = 1:winter…4:fall; DOI 10.24432/C5W894 |
| 17 | `write` | Create `src/00_audit.py` | Repeatable audit script |
| 18 | `shell` | `uv run python src/00_audit.py` | Wrote `results/data_audit.md`, `results/raw_file_hash.txt` |
| 19 | `edit` ×4 | Fix season block logic, table pipe, doc cross-check | Contiguous runs; no broken markdown |
| 20 | `shell` | Re-run audit | Blocks reconcile: 2011 79+92+94+89+11=365; 2012 sums to 366 |

## Post-write verification (2026-12-02, after artefacts were written)

| Check | Result |
|---|---|
| `data/raw/day.csv` SHA-256 recomputed | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` — identical to `results/raw_file_hash.txt` |
| Hash method | `hashlib.sha256` on file bytes via `uv run python` (a `Get-FileHash` attempt hit a transient file lock and was retried) |
| `data/raw/` file set | `day.csv` (57,569 B) + `Readme.txt` (5,607 B) — unchanged |
| `day.csv` CreationTime | 20/12/2013 12:10:44 — predates this session, consistent with an unmodified original |
| `day.csv` LastWriteTime | 02/12/2026 19:34:49 — unchanged since first observation |
| Unrequested file noticed | `results/checks/manual_checks.xlsx` (89,403 B), created 02/12/2026 20:11:25 by a process other than this session. **Not created, modified or deleted by this agent.** Left in place. |

## Assertions about side effects

- No tool call opened anything under `data/raw/` for writing.
- `data/raw/day.csv` SHA-256 is `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be`,
  before and after the audit run (recomputed by the script itself).
- During the audit no rental averages, correlations, models or statistical tests
  were computed. The supervised workflow later computed them, at the user's
  instruction and only as specified in `plan.md`; see below.
- No `season` or `weekday` code was recoded.

## Workflow tool evidence (steps 1–4)

Material calls only; trivial edits and repeated reads are grouped. Every run used
`C:\Users\Karlo\.local\bin\uv.exe run python ...` from the repository root.

| # | Step | Tool | Purpose | Key result |
|---|---|---|---|---|
| 21 | 1 | `write` | Create `src/workflow/01_prepare.py` | Pins the raw hash, validates, writes the derived file and log |
| 22 | 1 | `shell` | First run of `01_prepare.py` | 731 → 731 rows, 0 dropped; three presentation issues surfaced |
| 23 | 1 | `edit` | `dt.day_of_week`; offset-aware mtime; "max abs deviation" | Table intact; derived hash unchanged |
| 24 | 1 | `shell` | Clean re-run | 32 PASS; `workflow_daily.csv` 731 × 16, 56,839 B, SHA-256 `75c2c56f…cf19dc` |
| 25 | 2 | `write` | Create `src/workflow/_manifest.py` | One manifest writer, registry-driven (C-018) |
| 26 | 2 | `write` | Create `src/workflow/02_describe.py` | Counts, mean, sample SD, median by category; long-format headline |
| 27 | 2 | `shell` | First run of `02_describe.py` | 7 PASS; 463 / 247 / 21 / 0 days; difference −3,073.5005 |
| 28 | 2 | `edit` | Object-typed `value` column | Day counts now `463` / `21`, not `463.0` / `21.0` |
| 29 | 2 | `shell` | Re-run | 7 PASS; manifest lists 4 outputs |
| 30 | 3 | `write` | Create `src/workflow/03_model.py` | One OLS with HAC, Bartlett, `maxlags = 7` |
| 31 | 3 | `edit` | `ci.iloc[:, 0]` / `ci.iloc[:, 1]` | Avoids positional column ambiguity on the CI frame |
| 32 | 3 | `shell` | First run of `03_model.py` | 8 PASS; DW 1.0687; BG(7) 176.1225; `acorr_breusch_godfrey` future-API warning |
| 33 | 3 | `edit` | `result_object=False`; print HAC description | Warning gone; no function repr or memory address in the log |
| 34 | 3 | `shell` | Re-run | 8 PASS; DW and BG identical; manifest lists 9 outputs |
| 35 | 3 | `shell`, `read` | Read back `coefficients.csv`, `diagnostics.md`, `model_summary.txt` | 25 terms; 43 days with Cook's D > 4/n; 3 negative fitted values |
| 36 | 4 | `write` | Create `src/workflow/04_plot.py` | Two figures from saved CSVs; manifest refresh; raw hash re-check |
| 37 | 4 | `shell` | Run of `04_plot.py` | 25 PASS; 11 manifest rows; raw SHA-256 unchanged before and after |
| 38 | 4 | `read` | Re-open both PNGs | Axes, units, category codes and `n` labels present; category 4 annotated as undefined |
| 39 | 4 | `shell` | List outputs, manifest rows, covariance line | 11 files in `results/workflow`; covariance line reads as the HAC description |

### Assertions for the workflow

- `data/raw/day.csv` SHA-256 was `a6bcf826…a18be` at the step-1 gate and again
  immediately before and after step 4 wrote its figures. It is unchanged.
- No script opened a raw file for writing. Each step re-checked its own row count
  (731 → 731) and no row was excluded, trimmed, imputed or re-weighted.
- No analysis was re-run to produce this record; S7 was file edits only.
- `verification.md` was read once, read-only, during S7. It was not created or
  modified by this agent, and no number here depends on it.
- The only edits outside the workflow files were to the `prompts/` and `evidence/`
  logs (appended) and to `progress.md` (rewritten in place). No result file,
  script or derived data file was modified by the record step.

### Record-step tool evidence (S7)

| Tool | Purpose | Key result |
|---|---|---|
| `shell` | Enumerate repo, `prompts/`, `evidence/`; confirm `session_log.md` lives in `prompts/` | No root-level `session_log.md`; earlier segments end at S5 |
| `read` | `progress.md`, `prompts/session_log.md`, `prompts/2026-12-02_prompts.md`, `prompts/model_call_log.md`, `verification.md`, this file | Existing records preserved verbatim before appending |
| `edit` | `progress.md` (several in-place corrections); `prompts/session_log.md`, `prompts/2026-12-02_prompts.md`, `prompts/model_call_log.md` and this file (appends, plus one restore) | Appends and in-place corrections only; no deletions left in place |
| `shell` | UTF-8 decode check on `evidence/choices_workflow.md` | No mojibake in the file; the earlier mojibake was a console-decoding artefact only |
| `read` | Re-read `prompts/2026-12-02_prompts.md` after an edit | Original Prompt 3 text confirmed restored |

## Error-log tool evidence (S8, late 2026-12-02)

| Tool | Purpose | Key result |
|---|---|---|
| `shell` | `Get-Item mistakes.md`; search the repository for references to it | 0 bytes, created and last written 19:17:52; only reference was this log, row 6 |
| `read` | `results/workflow/prepare_log.md` | Confirms the offset-aware mtime (line 16) and "max abs deviation" wording (line 38) |
| `shell` | Grep `day_of_week`, the covariance line, the headline day rows; hash the derived file | Every anchor cited in entries 1–4 present; derived SHA-256 `75c2c56f…cf19dc` |
| `write` | Populate `mistakes.md` | 11,843 bytes; summary table, 8 entries, unavailable list, non-errors section |
| `edit` | Fix a mistyped evidence path; clarify entry 6's surviving pre-fix line; add a pointer in `progress.md` | No data, script or result file touched |
| `read` | Re-read `mistakes.md` | Entries and fields render as intended |
| `shell` | `Get-Date`; verify the corrected bullet and file size | 23:54 local; 11,843 bytes |
| `edit` | Add entry 9, its summary row, the attribution key wording, the header note and the unavailable bullet | 14,639 bytes |
| `shell` | Verify entry 9 and the timestamps | Entry 9 present; the 23:55 reference corrected to 23:54 |
| `read` | Re-read the entry-9 region and the file head | Consistent; no duplicated explanation |

Two trivia worth recording: one edit collapsed a list line break in entry 7 and
was restored immediately; the file has no pinned hash, so byte identity is not
claimed. No analysis was run in S8.

### Assertions for S8

- No script was executed and no output under `results/` was regenerated.
- `data/raw/day.csv` and `data/derived/workflow_daily.csv` still hash to
  `a6bcf826…a18be` and `75c2c56f…cf19dc`.
- The only files changed were `mistakes.md` and `progress.md`.
