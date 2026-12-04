# Model call log - comparison session

## Available model metadata (recorded, not inferred)

| Field | Value |
|---|---|
| Display name | **DeepSeek V4.1 Flash Free** |
| Provider ID | `opencode` |
| Model ID | `deepseek-v4.1-flash-free` |
| Variant | `default` |
| Build version | Not exposed by the harness. None is asserted or invented. |
| Harness | OpenCode; the session `version` field is `2.4.3` |
| Agent / mode | `plan` for Prompt 1; `build` for Prompts 2-5 |
| Session | `Comparison & Review`, `ses_dc35990bbffenyjxSHiT7uaptN` |

The display name, provider ID, model ID and variant are reproduced exactly as
exposed in the session configuration and in the per-message records. No build
number, parameter count, context length or release date was available.

## Provider/model change

The project's OpenCode session store contains **one** explicit `model-switched`
event. It occurred in the `Project Setup` session, before the first project
prompt, and it is the only recorded model switch in any project session.

| Field | Value |
|---|---|
| Session | `Project Setup`, `ses_dc807af1affecR3SEGOB5t2A4E` |
| Time (UTC) | 2026-12-02T18:17:13.731Z |
| Previous model | `big-pickle` |
| Previous provider | `opencode` |
| Previous variant | `default` |
| New model | `deepseek-v4.1-flash-free` |
| New provider | `opencode` |
| Point | Immediately before the first project-setup prompt at 2026-12-02T18:17:13.818Z |
| Preceding event | `/models` command at 2026-12-02T18:15:50.723Z, handled by `big-pickle` |

This is a **model change within the same provider** (`opencode`), not a provider
change. It predates the first project prompt, so the supervised run, the
autonomous run and the comparison all ran on `deepseek-v4.1-flash-free`. No later
`model-switched` event is recorded in the project's sessions.

Source: read-only query of the local OpenCode session store
(`C:\Users\Karlo\.local\share\opencode\opencode.db`), `session_message` row
`seq 44` in session `ses_dc807af1affecR3SEGOB5t2A4E`. The query returned model
and provider identifiers only; no account, credential or personal data is
reproduced here.

## Free-usage-limit interruptions

The comparison was interrupted three times by the provider's free-usage limit.
These are provider-side errors, not model switches: the per-message model ID is
the same before and after each error.

| Time (UTC) | Event | Model at the error | Result |
|---|---|---|---|
| 2026-12-03T16:34:51.498Z | assistant error `provider.free-limit`, HTTP 429 | `deepseek-v4.1-flash-free` | no output; session idle `failed` |
| 2026-12-03T16:45:56.738Z | assistant error `provider.free-limit`, HTTP 429 | `deepseek-v4.1-flash-free` | no output; session idle `failed` |
| 2026-12-03T20:45:03.585Z | assistant error `provider.free-limit`, HTTP 429 | `deepseek-v4.1-flash-free` | no output; session idle `failed` |
| 2026-12-04T19:51:14.022Z | harness date notice; session resumed | `deepseek-v4.1-flash-free` | work resumed |

The error message was: "Free usage limit reached. Connect a provider or
subscribe to OpenCode Go to keep going, or switch models." The resumed work on
2026-12-04 records the same model ID. No different model ID is asserted for the
resumed comparison.

## Calls in this comparison session

| # | Date (UTC) | Prompt | Output | Model |
|---|---|---|---|---|
| 1 | 2026-12-03T16:04:30.419Z | Initial comparison request; Plan mode | Proposal only. No files written. The proposal is not saved as a separate file; its approved scope is recorded in Prompt 2 and `results/comparison/README.md`. | `opencode` / `deepseek-v4.1-flash-free` |
| 2 | 2026-12-03T16:15:24.694Z | Approval; build mode | `src/comparison/_common.py` and `src/comparison/01_compare.py`; first tables under `results/comparison/`; `src/comparison/02_write_documents.py` was in progress when the free limit interrupted the work. | `opencode` / `deepseek-v4.1-flash-free` |
| 3 | 2026-12-03T16:45:56.711Z | Continue after the free limit | Free-limit error at 16:45:56.738Z; no files written. | `opencode` / `deepseek-v4.1-flash-free` |
| 4 | 2026-12-03T20:45:03.556Z | Continue after the free limit | Free-limit error at 20:45:03.585Z; no files written. | `opencode` / `deepseek-v4.1-flash-free` |
| 5 | 2026-12-04T19:51:14.028Z | Continue after the free limit | Finished `02_write_documents.py`; generated `comparison.md`, `claims_review.md`, `verification_ledger.md`, `README.md`, `run_log.md` and `manifest.csv`; reran both comparison scripts; saved this log and `evidence/choices_comparison.md`. | `opencode` / `deepseek-v4.1-flash-free` |

The agent mode changed from `plan` to `build` at 2026-12-03T16:15:24.625Z, when
Prompt 2 was approved. That is an agent-mode change, not a model change.

The comparison session was compacted automatically more than once. The stored
compaction records include 2026-12-03T16:19:01.905Z, 2026-12-04T19:53:55.975Z
and 2026-12-04T20:10:08.732Z; later compactions may follow. The second
compaction produced the checkpoint used when work resumed on 2026-12-04.
Compaction does not change the model ID.

## Data protection

No personal data was sent to a hosted model by this comparison. The comparison
read aggregate daily rental counts, calendar fields, normalized weather
measurements and saved result files. No row-level or identifying information was
transmitted.
