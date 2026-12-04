# Mistakes

Error log for this repository. Populated 2026-12-02 at 23:54 local (22:54 UTC)
from records that already existed in `progress.md`,
`prompts/session_log.md` and `evidence/2026-12-02_tool_evidence.md`. Entry 9,
the documentation gap, was added at 23:56 local (22:56 UTC).

No analysis was re-run to write this file, and no new issue was introduced.
Where a detail was never captured, it is marked **unavailable** rather than
reconstructed.

## Why this file was empty until now

`mistakes.md` was created with the workspace scaffolding at 19:17:52 on
2026-12-02 as a 0-byte file. Its modification time never changed: it was still
0 bytes when entry 9 was raised, about four and a half hours later.

- During the raw-data audit the agent read it and recorded "0 bytes"
  (`evidence/2026-12-02_tool_evidence.md`, row 6). It was known to be empty and
  was not used.
- The eight issues were recorded in `progress.md` § Errors found and corrected,
  in `prompts/session_log.md` § S6, and in the tool-evidence log. No script,
  instruction or manifest entry ever targeted `mistakes.md`.
- The earlier statement that the issues were "recorded" referred to those three
  logs. It was accurate about them but did not name the file, so it invited the
  inference that `mistakes.md` held the list. The logs were not wrong; the
  summary was ambiguous, and a file named `mistakes.md` sitting empty next to an
  error log is misleading. This file now consolidates those eight issue entries;
  § 9 records the documentation gap itself.

## How to read these entries

- **Attributed to the agent** means the agent found the problem while running or
  reading back its own output. **Attributed to the user** means Karlo found it.
  Entries 1–8 were all found by the agent and are **not** attributed to Karlo;
  his `verification.md` checks were made after those fixes and did not detect any
  of them. Entry 9 was user-detected. Entry 10 was flagged by the agent's manifest
  re-hash and raised by the user as Concern 11.
- The pre-fix versions of console output and files were overwritten on re-run,
  so exact warning text and exact fix timestamps are **unavailable**.
- "Numerical results changed" means counts, means, coefficients, standard errors
  or intervals. Formatting and text changes do not qualify.

## Summary

| # | Step | Issue | Detected by | Numerical results changed |
|---|---|---|---|---|
| 1 | 1 | pandas deprecation warning | agent, first run stderr | no |
| 2 | 1 | file mtime written as naive UTC | agent, reading written log | no |
| 3 | 1 | Markdown table broken by a pipe character | agent, reading written log | no |
| 4 | 2 | day counts written as `463.0` / `21.0` | agent, reading written CSV | no |
| 5 | 3 | `acorr_breusch_godfrey` future-API warning | agent, first run stderr | no |
| 6 | 3 | function repr with memory address in the log | agent, reading written summary | no |
| 7 | Environment | `uv` not on `PATH` | agent, resolving `uv` | no |
| 8 | Record step | edit deleted two lines from the prompts file | agent, re-reading the file | no |
| 9 | Documentation | `mistakes.md` empty; error log's location not named | **user**, opening the file | no |
| 10 | Results (external) | three result CSVs rewritten at 00:00; stored precision lost | agent re-hash; **user** (Concern 11) | no (rounding only) |

## 1 — pandas deprecation warning in step 1

- **What happened.** The step-1 script called `Series.dt.dayofweek`, which
  pandas flagged with a deprecation warning because the accessor is being
  renamed.
- **Where.** `src/workflow/01_prepare.py`, weekday/holiday consistency check;
  first run of step 1.
- **Detected by.** The agent, from the warning on stderr during the first run.
  Exact warning text **unavailable**.
- **Corrected.** Rewritten to `dt.day_of_week`. The current source uses
  `parsed.dt.day_of_week` (`src/workflow/01_prepare.py`, line 350).
- **Numerical results changed.** No. The derived file's SHA-256 is recorded as
  identical across step-1 runs (`75c2c56f…cf19dc`); it still matches that value.
- **Evidence.** `progress.md` § Errors, row 1; `prompts/session_log.md` § S6
  (step-detail paragraph); `evidence/2026-12-02_tool_evidence.md`, rows 22–24;
  current `src/workflow/01_prepare.py`.

## 2 — raw-file modification time rendered as naive UTC

- **What happened.** The step-1 log printed the input file's modification time
  as a naive (offset-less) UTC value, which misstates the local clock time.
- **Where.** `src/workflow/01_prepare.py`, run-identity block; the value lands in
  `results/workflow/prepare_log.md`.
- **Detected by.** The agent, on reading the log written by the first run.
  The exact pre-fix string is **unavailable**.
- **Corrected.** The time is rendered with the local UTC offset; the script now
  uses `datetime.now().astimezone().tzinfo` (line 266). The log shows
  `2026-12-02T19:34:49.716550112+01:00` (`prepare_log.md`, line 16).
- **Numerical results changed.** No. Presentation only.
- **Evidence.** `progress.md` § Errors, row 2; `prompts/session_log.md` § S6;
  `results/workflow/prepare_log.md`, line 16.

## 3 — Markdown table broken by a pipe character

- **What happened.** The step-1 log embedded `max |deviation|` inside a Markdown
  table cell. The `|` characters were parsed as column separators and split the
  row.
- **Where.** `src/workflow/01_prepare.py`, the validation message for
  `cnt = casual + registered`; the text lands in `prepare_log.md` § 1.
- **Detected by.** The agent, on reading the rendered log from the first run.
- **Corrected.** Reworded to "max abs deviation". The log now reads
  `0 violations, max abs deviation = 0` (`prepare_log.md`, line 38).
- **Numerical results changed.** No. The underlying check and its value are the
  same; only the label changed.
- **Evidence.** `progress.md` § Errors, row 3;
  `results/workflow/prepare_log.md`, line 38;
  `src/workflow/01_prepare.py`, lines 305–306.

## 4 — day counts serialised as `463.0` / `21.0`

- **What happened.** `headline.csv` stores both rental counts and day counts in
  one `value` column. Because some values are floats, pandas typed the column as
  float and wrote the day counts as `463.0` and `21.0`.
- **Where.** `src/workflow/02_describe.py`, headline construction;
  `results/workflow/headline.csv`.
- **Detected by.** The agent, on reading the CSV immediately after the first
  step-2 run. The pre-fix file was overwritten; its exact bytes are
  **unavailable**.
- **Corrected.** The `value` column is built explicitly as an object Series, so
  integers stay integers. The file now reads `463` and `21`
  (`headline.csv`, last two rows).
- **Numerical results changed.** No. The values were already the correct counts;
  only their serialised form changed. The difference and means were untouched
  (`-3073.5004628201173` in the same file).
- **Evidence.** `progress.md` § Errors, row 4; `prompts/session_log.md` § S6;
  `evidence/2026-12-02_tool_evidence.md`, rows 27–29;
  `results/workflow/headline.csv`.

## 5 — `acorr_breusch_godfrey` future-API warning

- **What happened.** The step-3 script called
  `statsmodels.stats.diagnostic.acorr_breusch_godfrey` without the
  `result_object` argument, which emits a warning that the default return type
  will change in a future release.
- **Where.** `src/workflow/03_model.py`, serial-correlation diagnostics; first
  run of step 3. The full warning text is **unavailable**; `progress.md`
  characterises it as a future-API warning.
- **Detected by.** The agent, from the warning on stderr during the first run.
- **Corrected.** The call now passes `result_object=False` and unpacks the
  stable four-value tuple.
- **Numerical results changed.** No. The re-run reproduced Durbin–Watson
  `1.0687` and Breusch–Godfrey LM(7) `176.1225`, the same values recorded after
  the change (`results/workflow/diagnostics.md` § 4).
- **Evidence.** `progress.md` § Errors, row 5; `evidence/2026-12-02_tool_evidence.md`,
  rows 32–34; `results/workflow/diagnostics.md` § 4.

## 6 — function repr with a memory address in the model summary

- **What happened.** `model_summary.txt` printed the raw covariance-options
  dictionary, which contains a function object. That rendered as a repr with a
  process-specific memory address, e.g. `<function weights_bartlett at 0x…>`,
  making the file look different on every run and harder to read.
- **Where.** `src/workflow/03_model.py`, `model_summary.txt` header;
  `results/workflow/model_summary.txt`.
- **Detected by.** The agent, on reading the summary after the first step-3 run.
  The pre-fix line survives only in the session transcript, not in a project
  file: it showed `<function weights_bartlett at 0x…>` inside the printed
  dictionary.
- **Corrected.** The script prints the human-readable description string instead.
  The file now reads "Standard Errors are heteroscedasticity and autocorrelation
  robust (HAC) using 7 lags and without small sample correction"
  (`model_summary.txt`, line 15).
- **Numerical results changed.** No. Text only; no estimate is stored in that
  line.
- **Evidence.** `progress.md` § Errors, row 6; `evidence/2026-12-02_tool_evidence.md`,
  row 33; `results/workflow/model_summary.txt`, line 15.

## 7 — `uv` not available on `PATH`

- **What happened.** `uv` is installed at `C:\Users\Karlo\.local\bin\uv.exe` but
  is not on the shell's `PATH`, so a bare `uv ...` invocation does not resolve.
- **Where.** Every shell invocation in this project; first hit at the start of
  the audit (Prompt 1), where a `uv --version` call was interrupted mid-run.
- **Detected by.** The agent, when locating the executable and confirming it is
  absent from `PATH` (`evidence/2026-12-02_tool_evidence.md`, rows 10–11). The
  interrupted call itself was stopped by the user, but the `PATH` diagnosis is
  the agent's.
- **Corrected.** Every run uses the full path,
  `C:\Users\Karlo\.local\bin\uv.exe run python ...`. Recorded in
  `prompts/session_log.md` § Harness events and § S6.
- **Numerical results changed.** No. It changes how commands are invoked, not
  what they compute.
- **Evidence.** `progress.md` § Errors, row 7;
  `evidence/2026-12-02_tool_evidence.md`, rows 10–11;
  `prompts/session_log.md` § Harness events.

## 8 — an edit deleted two lines from the prompts file (this record step)

- **What happened.** While appending the workflow prompts, an edit to
  `prompts/2026-12-02_prompts.md` replaced a block with only its heading,
  deleting the two-line introduction to Prompt 3 ("Sent by the user after the
  harness announced that Plan mode restrictions no longer applied.").
- **Where.** `prompts/2026-12-02_prompts.md`, § Prompt 3.
- **Detected by.** The agent, immediately afterwards, on re-reading the file to
  continue the append.
- **Corrected.** The two lines were re-inserted before the code fence and the
  file was re-read (lines 28–42) to confirm they are back. No hash of this file
  was pinned before the edit, so byte-level identity is not proven; the restored
  text matches the pre-edit text as read earlier in the same session.
- **Numerical results changed.** No. Documentation only; no script, data or
  result file was involved.
- **Evidence.** `progress.md` § Errors, row 8;
  `evidence/2026-12-02_tool_evidence.md` § Record-step tool evidence;
  `prompts/2026-12-02_prompts.md`, lines 28–42.

## 9 — documentation gap: empty `mistakes.md`, unlocated error log

- **What happened.** The eight issues above were stored in `progress.md`,
  `prompts/session_log.md` and the tool-evidence log, while `mistakes.md` stayed
  at 0 bytes. The status summaries described the errors as "recorded" without
  naming those files, so a reader who opened `mistakes.md` found nothing.
- **Where.** Repository root `mistakes.md`; `progress.md` § Errors found and
  corrected; the agent's summaries in this session. Not a code, data or result
  file.
- **Detected by.** The user, who opened `mistakes.md`, found it empty, and said
  so in this session. This is the only user-detected entry in this log; entries
  1–8 were found by the agent and are not attributed to the user. The moment of
  discovery is **unavailable**; it precedes this entry's write at 23:56 local.
- **Corrected.** The agent populated `mistakes.md` from the existing logs from
  23:54 local (22:54 UTC), without re-running any analysis, then added this entry
  and a pointer in `progress.md`. The earlier records themselves were not
  rewritten; only where they are consolidated and how they are signposted
  changed. Background is in § Why this file was empty until now and is not
  repeated here.
- **Effect.** Incomplete documentation and unclear reporting; no numerical
  results changed. No script was run, and no count, mean, coefficient, standard
  error or interval was recomputed or altered.
- **Evidence.**
  - `mistakes.md` — 0 bytes from 19:17:52 until 23:54 on 2026-12-02
    (`Get-Item` check at 23:54).
  - `evidence/2026-12-02_tool_evidence.md`, row 6 — the audit read of
    `mistakes.md` returned "0 bytes", so its emptiness was already visible.
  - `progress.md` § Errors found and corrected — the eight issue entries, plus
    the pointer to `mistakes.md` added at 23:54.
  - `prompts/session_log.md` § S7 — the record of the workflow, which lists its
    outputs and does not name `mistakes.md`.
  - `prompts/2026-12-02_prompts.md` § Prompt 8 — the request that produced the
    status summary.
  - The user's follow-up message reporting the empty file is **conversation-only
    and was not saved to a project file**.
  - `verification.md` — not evidence for this entry; its checks are numerical and
    do not cover documentation.

## 10 — three result CSVs rewritten outside the workflow (Concern 11)

- **What happened.** Between 00:00:18 and 00:00:35 on 2026-12-03, three workflow
  result files were rewritten by an unidentified process:
  `weather_summary.csv` (401 → 359 B), `headline.csv` (653 → 638 B) and
  `coefficients.csv` (4067 → 2984 B). Line endings changed from LF to CRLF;
  `weather_summary.csv` and `headline.csv` were rounded to 6 decimal places;
  `coefficients.csv` was re-rendered at variable spreadsheet-style precision and
  its booleans changed from `False`/`True` to `FALSE`/`TRUE`. The three manifest
  hashes no longer matched.
- **Where.** `results/workflow/weather_summary.csv`, `results/workflow/headline.csv`
  and `results/workflow/coefficients.csv`.
- **Detected by.** The agent's manifest re-hash at 00:03:55 on 2026-12-03 flagged
  the three mismatches; Karlo raised the issue as Concern 11. No agent tool call
  is recorded in the 00:00:18–00:00:35 window.
- **Cause.** **Unproven.** The rewrite carries a spreadsheet-save signature, and
  `results/checks/manual_checks.xlsx` was last saved 7 seconds before the first
  CSV. That is consistent with a manual spreadsheet save but is not proof, and no
  log records the action. The only pending agent command was read-only and ran at
  00:02:14, after the rewrite; it is not the cause.
- **Corrected.** The exact pre-rewrite bytes were recovered from the recorded
  `Get-Content` output in `opencode.db`, verified against the manifest's sha256
  and byte counts, and restored on 2026-12-03 at about 16:25 local. No analysis
  script was re-run and `manifest.csv` was not regenerated. All 11 manifest
  entries now match; `data/raw/day.csv` is still `a6bcf826…a18be` and
  `data/derived/workflow_daily.csv` is still `75c2c56f…cf19dc`.
- **Numerical results changed.** No. Counts, means, coefficients, standard errors
  and intervals agree at the displayed precision; the only loss was stored
  precision through rounding, and the exact originals were restored. The day
  counts were never changed (`463` / `21` in both versions).
- **Evidence.**
  - `evidence/concern11/investigation.md` — full findings and repair record.
  - `evidence/concern11/comparison.txt` — cell-level diff and numeric summary.
  - `evidence/concern11/reconstructed_from_logs/` and
    `reconstruction_ledger.csv` — recovered originals and manifest match.
  - `evidence/concern11/repair_verification.txt` — 11/11 manifest matches and
    input hashes after restoration.
  - `evidence/concern11/hash_ledger.csv` and
    `evidence/concern11/current_state_2026-12-03_1610/` — preserved rewritten
    versions.

## Details marked unavailable

- Exact warning strings for entries 1 and 5.
- Exact dates/times at which entries 1–6 were fixed (only the final run
  timestamps exist: `prepare_log.md` 2026-12-02T20:06:09+00:00,
  `model_summary.txt` 2026-12-02T20:13:51+00:00).
- Pre-fix contents of `prepare_log.md`, `headline.csv`, `model_summary.txt` and
  the first-run console output; all were overwritten on re-run.
- The clock time, on 2026-12-02, when the user opened `mistakes.md` and found it
  empty (entry 9). Only the order is known: after the 23:39–23:42 record and
  before this entry's 23:56 write.
- The actor and exact action behind the 00:00:18–00:00:35 rewrite of the three
  CSVs (entry 10). No tool call or other log entry records it; the cause remains
  unproven.
- How many shell calls used a bare `uv` before the full path was adopted.

## Not recorded as errors

- **Console mojibake.** Reading `evidence/choices_workflow.md` through PowerShell
  once displayed em dashes as ` ?"`. Decoding the file as UTF-8 showed no
  mojibake: the file was fine, the console rendering was not. No fix was needed
  and nothing was changed.
- **Console lines truncated in the session transcript.** Long output was cut for
  display; the files on disk were complete and were read back separately.
