# Model call log - reproduction check

## Model calls inside the analysis

None. The reproduction is five script runs plus one comparison script:

```text
src/workflow/01_prepare.py
src/workflow/02_describe.py
src/workflow/03_model.py
src/workflow/04_plot.py
src/autonomous/run_all.py
src/reproduction/01_compare.py
```

None of these calls a model or a hosted service. They read local files, fit one
OLS model with statsmodels, write local files and hash local files. The model
name that `results/autonomous/environment.csv` records is read from the harness
environment at run time; it is metadata about the agent session, not a call
made by the pipeline.

## Agent session that performed the check

| Field | Value |
|---|---|
| Date | 2026-12-04 |
| Model name | DeepSeek V4.1 Flash Free |
| Model ID | `opencode/deepseek-v4.1-flash-free` |
| Provider | `opencode` |
| Build version | Not exposed by the harness. None is asserted. |
| Session | Step 25 reproduction (continuation of the comparison session) |

The model name and ID above are the values the harness exposes for this
session. No build or patch version is available, so none is invented.

## Prompts

The prompts for this step are the user messages in the session transcript.
They are not duplicated here, because copying chat text into the repository
would create a second, drift-prone copy of the instruction. The saved artefacts
that the prompts produced are `results/reproduction/` and
`evidence/choices_reproduction.md`.

## Provider and model continuity

The comparison-phase log (`prompts/model_call_log_comparison.md`) records the
provider/model switch from `big-pickle` to `deepseek-v4.1-flash-free` at
`2026-12-02T18:17:13.731Z`, before the first project prompt.

Re-checked for this step with a read-only query of
`C:\Users\Karlo\.local\share\opencode\opencode.db`:

- Records carrying a `previous` model: **1**, in session
  `ses_dc807af1affecR3SEGOB5t2A4E` (Project Setup), `previous.id = big-pickle`,
  `model.id = deepseek-v4.1-flash-free`.
- Messages with a model ID: 742 on `deepseek-v4.1-flash-free` and 4 on
  `big-pickle`, all under provider `opencode`.
- The current session (`ses_dc35990bbffenyjxSHiT7uaptN`) has no message on any
  other model.

A plain text search for the string `model-switched` also matches two
compaction summaries in the current session that merely quote the comparison
log. Those are summaries, not switch events, and they record
`deepseek-v4.1-flash-free`. The counts above come from the `previous` field, not
from text matching.

No further model switch occurred during the reproduction step. The three
free-limit interruptions and the resume during the comparison phase are
recorded in `prompts/model_call_log_comparison.md`; they did not change the
model ID.
