# Progress

Updated: 2026-12-03, 16:25 local (15:25 UTC).

## Status

**Steps 21 and 22 are complete.** These are Karlo's numbers, recorded verbatim;
no file in this repository defines Steps 21–23, so what they cover is not
recorded here. **The next task is Step 23, the autonomous run in a fresh
session**, named by Karlo on 2026-12-03 and **not started**. Equating "Step 23"
with `plan.md` §10 step 3 (the autonomous implementation) is an assumption from
its description, not a recorded fact; `plan.md` numbers its own steps 0–4.

**Concern 11 is resolved.** The three result CSVs rewritten at 00:00:18–00:00:35
on 2026-12-03 were restored on 2026-12-03 from byte-exact reconstructions of the
pre-rewrite files. All 11 `manifest.csv` entries now match and the raw-data hash
is unchanged. No analysis was re-run and the manifest was not regenerated. The
cause of the original rewrite remains unproven. Details:
`evidence/concern11/investigation.md`; verification:
`evidence/concern11/repair_verification.txt`.

**Work is stopped.** Apart from the approved Concern 11 repair, work stopped on
2026-12-03 at Karlo's request and nothing is running. A fresh session will have
no access to this conversation, so the handover is `plan.md`, this file,
`data/README.md`, and the `prompts/` and `evidence/` folders.

The supervised workflow (project steps 1–4) is complete and was run in order, one
script at a time, each stopped for review before the next. The four scripts, the
eleven workflow outputs and the output-to-script manifest exist. The narrative
record is `prompts/session_log.md` § S6–S10; prompts and responses for the record
steps are in `prompts/`.

**Not started:** Step 23 and the autonomous implementation, the implementation
comparison, any write-up, and the manual Excel check. This agent has not
performed any manual verification and does not report one. A separate file,
`verification.md`, exists at the repository root; it is not a workflow output,
was not written or edited by this agent, and its contents are not used as
evidence for any number below.

## Where work stands

| Area | Status | Artefact |
|---|---|---|
| Raw data audit | Complete (earlier) | `results/data_audit.md`, `src/00_audit.py` |
| Input integrity | Verified before and after step 4 | `results/raw_file_hash.txt` |
| Plan | Unchanged; executed layout differs from §10 (C-001) | `plan.md` |
| Step 1 — prepare | Complete, passed | `src/workflow/01_prepare.py`; `data/derived/workflow_daily.csv`; `results/workflow/prepare_log.md` |
| Step 2 — describe | Complete, passed | `src/workflow/02_describe.py`; `weather_summary.csv`; `headline.csv` |
| Step 3 — model | Complete, passed | `src/workflow/03_model.py`; `coefficients.csv`; `model_summary.txt`; `diagnostics.md`; 2 residual PNGs |
| Step 4 — plot + manifest | Complete, passed | `src/workflow/04_plot.py`; 2 figures; `manifest.csv` (11 outputs) |
| Choices log | 19 records, index and plan-decision status updated | `evidence/choices_workflow.md` |
| Step 21 | Complete (reported by Karlo, 2026-12-03) | No project artefact defines this number |
| Step 22 | Complete (reported by Karlo, 2026-12-03) | No project artefact defines this number |
| Step 23 — autonomous run in a fresh session | **Next task; not started** | nearest equivalent is `plan.md` §10 step 3 (assumption) |
| Concern 11 — rewritten CSVs | **Resolved 2026-12-03**: restored from recovered originals; 11/11 manifest hashes match | `evidence/concern11/investigation.md`; `evidence/concern11/repair_verification.txt` |
| Instruction/plan snapshots | Copies made 2026-12-02 20:44:37, **after** the workflow; not pre-workflow captures despite their names | `evidence/SNAPSHOT_LIMITATION.md` |
| Session archive | Prompts 1–12 recorded (4–5 text unavailable); responses 8–11; tool evidence | `prompts/`, `evidence/` |
| Manual Excel check | **Not performed** (C-015) | — |
| Write-up | **Not started** | — |

Nothing in `data/raw/`, `results/data_audit.md`, `results/raw_file_hash.txt`,
`results/checks/` or the `evidence/` snapshots was modified or deleted.
`prompts/` and `evidence/` gained append-only records across S6–S9 when the
workflow was written up and the session was archived; earlier entries were not
rewritten. On 2026-12-03 the three result CSVs were restored to their
pre-rewrite bytes; the rewritten versions remain preserved under
`evidence/concern11/`, and `data/raw/` and the derived file were not touched.

## Runs

| Step | Command (all via full path, see note) | Result |
|---|---|---|
| 1 | `uv run python src/workflow/01_prepare.py` | PASSED; 32 checks |
| 2 | `uv run python src/workflow/02_describe.py` | PASSED; 7 checks |
| 3 | `uv run python src/workflow/03_model.py` | PASSED; 8 checks |
| 4 | `uv run python src/workflow/04_plot.py` | PASSED; 25 checks |

`uv` is not on this shell's `PATH`; every run used
`C:\Users\Karlo\.local\bin\uv.exe run ...`. Versions: uv 0.13.12, Python 3.15.2,
pandas 3.1.2, numpy 2.5.5, statsmodels 0.15.0, scipy 1.18.1, matplotlib 3.11.2.

## Checks that passed (72 in total, final runs)

- **Step 1 (32):** pinned SHA-256 and size; 731 × 16 shape and documented column
  order; integer/float dtypes; 0 missing cells, 0 full-row duplicates, 0
  negative count/weather values; `weathersit` in 1–4; `cnt = casual +
  registered` with 0 violations; `instant` exactly 1…731; 0 unparseable or
  non-canonical dates; 0 duplicate dates; 731 distinct dates spanning
  2011-01-01…2012-12-31 with 0 missing calendar days; `yr`, `mnth`, inferred
  `weekday` and `workingday` consistent with `dteday`; 0 rows reordered; every
  gap one day; 731 rows out; output re-read exactly equal.
- **Step 2 (7):** derived file 731 × 16; required columns; 0 missing
  `weathersit`/`cnt`; codes in 1–4; counts sum to 731; category 4 = 0 days.
- **Step 3 (8):** 731 rows; 0 unparseable dates; ascending; model columns
  present; 0 missing model cells; observed categories `[1, 2, 3]`; `nobs = 731`;
  design rank 25 of 25.
- **Step 4 (25):** all inputs present; summary categories and 4 rows; counts sum
  to 731; category 4 `n = 0` and mean undefined; means present for 1–3;
  headline row, label naming both categories, and value equal to mean 3 − mean 1
  within 1e-9; derived series 731 rows, 0 unparseable, ascending, 21 category-3
  days; both PNGs non-empty; manifest lists 11 outputs; raw SHA-256 unchanged
  before and after.

Record-step re-check (outside the 72): every one of the 11 `manifest.csv` rows
was re-hashed against its file — 0 mismatches — and `data/raw/day.csv` still
hashes to `a6bcf826…a18be` (57,569 bytes). No result file was touched by the
record step.

That was true at 23:42 on 2026-12-02. At 00:00:18–00:00:35 on 2026-12-03, three
of those files were rewritten by an unidentified process: `weather_summary.csv`,
`headline.csv` and `coefficients.csv`. Their manifest hashes no longer matched
and stored precision was lost. They were restored on 2026-12-03 from byte-exact
reconstructions of the pre-rewrite files; all 11 manifest hashes match again.
The cause remains unproven. See Concern 11.

## Recorded results

Numbers below are quoted from the named file. The three CSVs were restored to
their full-precision pre-rewrite bytes on 2026-12-03; the unrounded headline
value `-3073.5004628201173` is in `headline.csv` and was also preserved in
`prompts/2026-12-02_responses.md`.

| Quantity | Value | Source |
|---|---|---|
| Days per category | 463 / 247 / 21 / 0 | `weather_summary.csv` |
| Crude mean(3) − mean(1) | −3,073.50 rentals/day | `headline.csv` |
| Adjusted weathersit 3 vs 1 | −1,981.52 (95% CI −2,506.30 to −1,456.75) | `coefficients.csv` |
| Adjusted weathersit 2 vs 1 | −456.05 (95% CI −626.86 to −285.24) | `coefficients.csv` |
| Model | n = 731, k = 25, df = 706, R² = 0.829 | `model_summary.txt` |
| Durbin–Watson | 1.0687 | `diagnostics.md` |
| Breusch–Godfrey (7 lags) | LM = 176.1225, p ≈ 1.3e-34 | `diagnostics.md` |
| Negative fitted values | 3, minimum −1,274.98 | `diagnostics.md` |
| Cook's D > 4/n | 43 of 731 | `diagnostics.md` |

These are conditional associations, not causal effects. No adjusted estimate,
interval or p-value was revised after being seen.

## Errors found and corrected

All were implementation or presentation issues found during the step they
belonged to (row 8 belongs to this record step). **None changed a count, mean,
coefficient, standard error or interval.** The derived file's SHA-256 was
identical across step-1 runs (`75c2c56f…cf19dc`). No error is listed that was
not actually observed.

| # | Where | Problem | Fix |
|---|---|---|---|
| 1 | Step 1 | `Series.dt.dayofweek` raised a pandas deprecation warning | use `dt.day_of_week` |
| 2 | Step 1 | raw-file mtime was rendered as a naive UTC value | render with the local UTC offset |
| 3 | Step 1 | `max |deviation|` inside a Markdown table cell broke the table | reworded to "max abs deviation" |
| 4 | Step 2 | day counts serialised as `463.0` / `21.0` because the column also held floats | object-typed value column; CSV now reads `463` / `21` |
| 5 | Step 3 | `acorr_breusch_godfrey` emitted a future-API warning | call with `result_object=False`; statistics unchanged on re-run |
| 6 | Step 3 | covariance-options line embedded a function repr with a memory address | print the HAC description string instead |
| 7 | Environment | `uv` not on `PATH` | invoked by full path; recorded in the session log |
| 8 | Record step | an edit to `prompts/2026-12-02_prompts.md` deleted the two-line introduction to Prompt 3 | restored immediately and re-read to confirm the original text is back; no other file affected |

No validation check failed in a final run. No data problem was found that
required a decision: zero missing cells, duplicates, negative values or date
gaps.

The eight entries above are consolidated, with detection attribution and evidence
references, in `mistakes.md`. That file is the detailed error log; this table
stays the summary.

## Concerns (item 11 resolved)

1. **No independent check by this agent.** `plan.md` §11's Excel reproduction of
   mean(3) − mean(1) is deferred by C-015. No manual figure is recorded here, so
   the script result is not independently confirmed by the agent. The
   user-authored `verification.md` is present but is not treated as agent
   evidence and was not used to adjust anything.
2. **Single implementation only.** Only the supervised implementation exists;
   Step 23 (the fresh autonomous analysis) and the comparison have not started,
   so the plan's two-implementation verification is outstanding.
3. **Residual autocorrelation is strong** (DW 1.0687; BG(7) = 176.12). HAC(7)
   standard errors allow for it up to 7 lags, but the intervals remain
   conditional on the mean specification; the residual drift by quarter suggests
   the two-level `yr` term does not capture within-year growth.
4. **The linear model predicts negative rentals on 3 days** (minimum −1,274.98).
   A Poisson or negative-binomial model would be a different specification and
   was not fitted.
5. **Category 3 is sparse and unevenly spread:** 21 days, none in May, June or
   August, none on Fridays; eight category-3 month cells hold 1–4 days. The
   adjusted category-3 estimate rests on thin within-month variation.
6. **Category 4 cannot be estimated** (0 days); it is reported, not estimated.
7. **`season` label conflict remains unresolved** and `season` remains excluded.
8. **Executed layout differs from `plan.md` §10 and §11** (different script
   names; no Excel hand-off file). The plan text was deliberately left unchanged
   (C-001, C-016), so the divergence must be stated in any write-up.
9. **No write-up exists.** No causal claim has been made or is licensed.
10. **The manifest lists only outputs that exist.** A missing row means "not
    produced yet", not "withdrawn" (C-018).
11. **Resolved — three result CSVs were rewritten outside the workflow** at
    00:00:18–00:00:35 on 2026-12-03: `weather_summary.csv` (401 → 359 B),
    `headline.csv` (653 → 638 B) and `coefficients.csv` (4067 → 2984 B).
    Line endings became CRLF and stored precision was lost through rounding.
    The writing process was not observed and the cause remains unproven. The
    exact pre-rewrite bytes were recovered from the recorded tool output and
    restored on 2026-12-03; all 11 manifest hashes match and the raw-data hash is
    unchanged. No analysis was re-run and the manifest was not regenerated. See
    `evidence/concern11/investigation.md`.

## Next actions (not started)

- **Step 23 — the autonomous run, in a fresh session.** The next task, named by
  Karlo on 2026-12-03. Not started. Concern 11 is resolved, so this is unblocked.
  It will need its own prompt, run identity and outputs under `results/`; nothing
  here anticipates its findings.
- Manual Excel check against `data/raw/day.csv` (C-015) — Karlo's task; record
  the result and date in `evidence/` if performed.
- Implementation comparison (`plan.md` §10 step 4) — only after Step 23.
- Write-up using only `results/workflow/` numbers, with the manifest naming the
  producing script for each.
