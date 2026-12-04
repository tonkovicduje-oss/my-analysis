# Tool evidence log — 2026-12-03

Session segment S9: pre-autonomous status update and archive of the record
steps. No analysis was run. Raw data is unchanged.

## Status and archive calls

| Tool | Purpose | Key result |
|---|---|---|
| `shell` | Clock and search for "Step 18/21/22/23" across the repo | 00:00:30 +01:00; **no** project file defines those step numbers |
| `read` | `plan.md` §10–§11; tail of `progress.md` | Plan uses its own steps 0–4; §10 step 3 is the autonomous implementation |
| `edit` | `progress.md` status, work table, concern 2, next actions | Steps 21–22 recorded as complete; Step 23 named as next; mapping to §10 flagged as an assumption |
| `edit` | `prompts/2026-12-02_prompts.md` | Prompts 9–10 appended verbatim |
| `write` | `prompts/2026-12-03_prompts.md` | Prompt 11 verbatim; harness date notice noted as a harness event |
| `write` | `prompts/2026-12-02_responses.md` | Responses to Prompts 8–10 transcribed, with a provenance caveat |
| `edit` | `prompts/session_log.md` | S8 and S9 added; shared-context date and mode updated; Known gaps 8–9 |
| `edit` | `prompts/model_call_log.md` | Calls 9–11 added |
| `edit` | `evidence/2026-12-02_tool_evidence.md` | S8 section appended |
| `write` | This file | S9 evidence |

## Integrity check at 00:03 local

| Item | Result |
|---|---|
| `data/raw/day.csv` SHA-256 | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` (unchanged) |
| `data/derived/workflow_daily.csv` SHA-256 | `75c2c56f116c9ebbd9bcb06087c2b7fffc7b8f8225dd37d388aa7e1996cf19dc` (unchanged) |
| `results/workflow/manifest.csv` rows | 11 |
| Manifest hashes matching their files | 8 of 11 |
| Mismatches | `weather_summary.csv`, `headline.csv`, `coefficients.csv` |

### External modification of three result files

Observed while re-hashing the manifest. This was **not** caused by this agent:
no script was run in S8 or S9, and no `results/` file was opened for writing.

| File | Size before → after | LastWriteTime | SHA-256 in manifest → now |
|---|---|---|---|
| `weather_summary.csv` | 401 → 359 B | 2026-12-03 00:00:35 | `bb4f25b3…37ed` → `eb55bf08…5465` |
| `headline.csv` | 653 → 638 B | 2026-12-03 00:00:18 | `791b627a…f47e` → `dfd41dbd…598e` |
| `coefficients.csv` | 4067 → 2984 B | 2026-12-03 00:00:25 | `e2644867…01ea` → `3b2abd86…dbec` |

Observed properties of the rewritten files:

- Line endings changed from LF to CRLF.
- Numeric values are rounded to 6 decimal places (e.g. `4876.786177` instead of
  `4876.7861771058315`).
- In `headline.csv`, the day counts are again written as `463.000000` and
  `21.000000`, undoing the formatting fix from step 2.
- At 6 dp, all values still agree with the recorded results: means
  4,876.786177 / 4,035.862348 / 1,803.285714, difference
  `-3073.500463`, and weather coefficients `-456.048900` and `-1981.520674`.
- File creation times are unchanged (21:09–21:13 on 2026-12-02); only the
  modification times moved, consistent with an in-place save by some editor.

The cause is **unavailable**: the writing process was not observed or logged. The
files were **not regenerated**, because doing so would re-run steps 2–3 and was
not authorised. The manifest was left as written by step 4 and is now stale for
these three rows; it lists the sizes and hashes from 2026-12-02.

No row, count or coefficient changed in substance, but full stored precision is
lost in those three files, and the manifest can no longer verify them.

## Assertions

- No analysis was started, resumed or re-run in S9.
- No file under `data/raw/` was opened for writing.
- No file under `results/` was written by this agent in S9; the three modified
  files were written by an unidentified process at 00:00 local. This segment's
  first call (00:00:30) read the clock and searched Markdown files only.
- The only files this agent wrote in S9: `progress.md`,
  `prompts/2026-12-03_prompts.md`, `prompts/2026-12-02_responses.md`,
  `prompts/2026-12-02_prompts.md` (append), `prompts/session_log.md` (append),
  `prompts/model_call_log.md` (append), `evidence/2026-12-02_tool_evidence.md`
  (append), and this file.

## S10 — stop and handover (00:07–00:10 local)

| Tool | Purpose | Key result |
|---|---|---|
| `shell` | Clock; list `results/workflow`; search for temp/lock files | 00:07:55; no stray `~$` or `.tmp` files under the project |
| `shell` | Per-file manifest hash check | 8 of 11 match; the same three CSVs differ; `model_summary.txt` **matches** |
| `edit` | `prompts/2026-12-03_prompts.md` | Prompt 12 appended verbatim |
| `write` | `prompts/2026-12-03_responses.md` | Response 11 transcribed; response 12 noted as unstored |
| `edit` | `progress.md` | Stop recorded; Step 23 restated as "the autonomous run in a fresh session"; Concern 11 marked unresolved |
| `edit` | `prompts/session_log.md` | S10 added; Known gap 10 added; gap 8 updated |
| `edit` | `prompts/model_call_log.md` | Call 12 added |
| `shell` | Final integrity check | 00:09:04; raw `a6bcf826…a18be`, derived `75c2c56f…cf19dc`; 11 manifest rows; 3 known diffs |

### Metadata-only change observed at the stop

`results/workflow/model_summary.txt` has a LastWriteTime of
2026-12-02 **23:58:54**, later than the 21:14:22 that step 3 gave it, but its
SHA-256 still equals the manifest value. The content is unchanged; only the
modification time moved. This agent did not write it and cannot say what did.
It is an observation, not an error, and nothing was done about it.

### Final state at the stop

| Item | Value |
|---|---|
| `data/raw/day.csv` | `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be` |
| `data/derived/workflow_daily.csv` | `75c2c56f116c9ebbd9bcb06087c2b7fffc7b8f8225dd37d388aa7e1996cf19dc` |
| Workflow scripts | Unmodified since 2026-12-02 21:06–23:36 |
| Manifest rows | 11 |
| Manifest mismatches | the three CSVs rewritten at 00:00 (Concern 11) |

### Assertions for S10

- No analysis was run; no script was executed.
- No file under `data/` or `results/` was written by this agent in S10.
- Files written in S10: `progress.md`, `prompts/2026-12-03_prompts.md`,
  `prompts/2026-12-03_responses.md`, `prompts/session_log.md`,
  `prompts/model_call_log.md`, and this file.
