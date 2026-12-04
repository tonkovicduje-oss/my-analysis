# Choices workflow

Running log of analytical and methodological choices for this project.

## How to use this file

- Log a choice **when it is made**, not retroactively, so it cannot be reshaped
  after results are known.
- One record per choice. Copy the template at the bottom, give it the next free
  `C-###` id, and add a row to the index.
- If a choice changes later, **do not overwrite** the original record. Add a new
  record that supersedes it and set the old one's status to `superseded`, naming
  the new id.
- Every record must point to the evidence that supports it: a file under
  `results/` (with the script that produced it), a documented source, or a
  conversation reference. "It seemed reasonable" is not evidence.
- Choices that are *not* made — deliberately deferred — are still choices. Log
  them with status `deferred` and say who needs to decide.

Prior narrative context for choices already taken lives in
`prompts/session_log.md` (segments S1–S5). Those are **not** backfilled here; if
they need formal records, add them with their honest original date and mark them
`backfilled`.

## Status values

| Status | Meaning |
|---|---|
| `proposed` | Suggested, not yet accepted |
| `approved` | Accepted and in force |
| `deferred` | Consciously postponed; no decision yet |
| `superseded` | Replaced by a later record (name it) |
| `reversed` | Undone, with the reason recorded |

## Choice index

| Id | Date | Session | Short title | Status | Supersedes |
| --- | --- | --- | --- | --- | --- |
| C-001 | 2026-12-02 | S6 | Workflow script layout and output paths | approved | — |
| C-002 | 2026-12-02 | S6 | Derived file schema and sole downstream input | approved | — |
| C-003 | 2026-12-02 | S6 | Input pinning, hard-fail validation, zero exclusions | approved | — |
| C-004 | 2026-12-02 | S6 | Sample SD and median added; category 4 undefined | proposed | — |
| C-005 | 2026-12-02 | S6 | `headline.csv` long format and explicit contrast label | proposed | — |
| C-006 | 2026-12-02 | S6 | Crude difference as point estimate only | approved | — |
| C-007 | 2026-12-02 | S6 | Formula spelling and reference levels | approved | — |
| C-008 | 2026-12-02 | S6 | HAC maxlags = 7 only | approved | — |
| C-009 | 2026-12-02 | S6 | z-based HAC confidence intervals | approved | — |
| C-010 | 2026-12-02 | S6 | Breusch–Godfrey at 7 lags; DW on date order | approved | — |
| C-011 | 2026-12-02 | S6 | Residual diagnostic plots saved as PNG | approved | — |
| C-012 | 2026-12-02 | S6 | Influence and extreme-value reporting rules | approved | — |
| C-019 | 2026-12-02 | S6 | Residual-pattern summaries in fixed bins | approved | — |
| C-013 | 2026-12-02 | S6 | Figure design rules | approved | — |
| C-014 | 2026-12-02 | S6 | Manifest assembled by step 4 | superseded | superseded by C-018 |
| C-015 | 2026-12-02 | S6 | Excel verification deferred and manual | approved | — |
| C-016 | 2026-12-02 | S6 | Supervised implementation only | approved | — |
| C-017 | 2026-12-02 | S6 | Run identity and logging | approved | — |
| C-018 | 2026-12-02 | S6 | Incremental manifest updates via a shared helper | approved | C-014 |

## Record template

```markdown
### C-___ — <short title>

- **Date/time:**
- **Session / prompt:**
- **Status:** proposed | approved | deferred | superseded | reversed

**Decision.** What was decided, in one or two sentences.

**Context.** What problem or ambiguity prompted the decision.

**Options considered.**
1. Option A —
2. Option B —
3. Option C —

**Option chosen.** A / B / C, and why.

**Rationale.** Why this is defensible. State the reasoning, not just the outcome.

**Evidence.** File paths, script names, source documents, or conversation
references that support the decision.

**Impact and reversibility.** What downstream results this affects, and how hard
it would be to undo.

**What this does not license.** Any conclusion that must not be drawn from this
choice (e.g. causal language, physical units, extrapolation).

**Approved by.** Karlo / undecided.

**Follow-up.** Anything that must happen because of this choice.
```

## Records

### C-001 — Workflow script layout and output paths

- **Date/time:** 2026-12-02, ~21:00 local (recorded when step 1 was authorised)
- **Session / prompt:** S6 — workflow design; user instruction to use `src/workflow/01_prepare.py` … `04_plot.py` and `results/workflow/`
- **Status:** approved

**Decision.** The supervised run is implemented as four scripts under `src/workflow/`, writing to `data/derived/` and `results/workflow/`. `plan.md` is not edited; its §10 script filenames are treated as superseded **for execution only**.

**Context.** `plan.md` §10 names `src/01_design_checks.py`, `src/02_primary_contrast.py` and `src/10_adjusted_supervised.py` and writes to `results/*.md`. The user supplied a different, fixed layout after the plan was agreed.

**Options considered.**
1. Implement under the §10 filenames.
2. Implement the user's layout and leave the plan text unchanged.
3. Implement the user's layout and rewrite §10.

**Option chosen.** 2, because the user explicitly fixed the paths and separately instructed that no plan section be replaced.

**Rationale.** Leaving the agreed plan intact preserves the record of what was agreed before execution; the divergence is recorded here instead of being silently erased. A reader can see both the plan and the executed layout.

**Evidence.** `plan.md` §10; `evidence/plan_before_workflow.md`; this conversation; `results/workflow/manifest.csv` (written by step 4).

**Impact and reversibility.** Affects every output path. Reverting means renaming files and updating the manifest. Any write-up must state that the executed layout differs from the plan's file names.

**What this does not license.** It does not amend `plan.md` §10 or §11, and does not authorise the autonomous implementation or the comparison step.

**Approved by.** Karlo.

**Follow-up.** Manifest must record actual paths, not the plan's intended ones.

---

### C-002 — Derived file schema and sole downstream input

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 1 instruction; `data/derived/workflow_daily.csv`
- **Status:** approved

**Decision.** `data/derived/workflow_daily.csv` keeps the raw file's **16 columns in their original order**, with `dteday` re-emitted as ISO `YYYY-MM-DD` after a strict parse. No derived columns are added (no parsed-date copy, no dummies, no lags, no IDs). Steps 2–4 read only this file, never `data/raw/day.csv`.

**Context.** Downstream steps need a single validated, sorted input. Adding derived columns would create undocumented variables and invite accidental reuse.

**Options considered.**
1. Pass the raw file through unchanged.
2. Keep 16 columns, normalise dates to ISO.
3. Add convenience columns (parsed date, year, dummies).

**Option chosen.** 2.

**Rationale.** The raw file is already ISO-formatted in practice, but normalising after a strict parse guarantees the round-trip is explicit and verified. Keeping the schema identical means no hidden variable enters any later model.

**Evidence.** `results/data_audit.md` (16 columns, documented order); `src/workflow/01_prepare.py`; `results/workflow/prepare_log.md`.

**Impact and reversibility.** All later steps depend on this schema. Changing it later requires re-running steps 1–4.

**What this does not license.** It does not license recoding `season` or `weekday`, and adding a column later would be a new logged choice.

**Approved by.** Karlo (accepted with the instruction to implement step 1).

**Follow-up.** Step 1 asserts 16 columns in and 16 out.

---

### C-003 — Input pinning, hard-fail validation, zero exclusions

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 1 instruction ("No unapproved exclusions")
- **Status:** approved

**Decision.** Step 1 recomputes the SHA-256 of `data/raw/day.csv` and stops if it differs from `results/raw_file_hash.txt`. Every validation failure aborts the run before any output file is written. The run enforces **731 rows in → 731 rows out, 0 dropped, 0 added**, and records the exclusion reason as "none — no exclusion is approved or applied".

**Context.** `plan.md` §9.8 requires re-verification of the hash on every run because `data/raw/` was observed to be unstable. The plan also forbids silent drops.

**Options considered.**
1. Trust the audit and skip the hash check.
2. Verify the hash and hard-fail on any validation problem.
3. Verify the hash but continue with a warning.

**Option chosen.** 2.

**Rationale.** A run whose input cannot be identified is not reproducible. Continuing after a failed check would produce results that look valid but are not.

**Evidence.** `plan.md` §3, §9.8, §10; `results/raw_file_hash.txt`; `results/workflow/prepare_log.md`.

**Impact and reversibility.** Any legitimate change to `day.csv` requires a new audit and a new hash record, not a bypass.

**What this does not license.** It does not license dropping rows to make a check pass, and it does not make the file's contents correct — only identical to what was audited.

**Approved by.** Karlo (accepted with the instruction to implement step 1).

**Follow-up.** Failure paths produce no partial output; the reason goes to stderr with a non-zero exit.

---

### C-004 — Sample SD and median added; category 4 undefined

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 2 instruction (counts, means, SDs, medians by `weathersit`)
- **Status:** approved

**Decision.** `weather_summary.csv` reports `n`, mean, **sample** standard deviation (`ddof=1`) and median of `cnt` per category. Category 4 appears with `n = 0`, blank statistics and `status = undefined`, with a note that this is not a mean of zero.

**Context.** `plan.md` §4 fixes counts and means and requires category 4 to be reported as `n = 0` with an undefined mean; the user added SD and median.

**Options considered.**
1. Population SD (`ddof=0`).
2. Sample SD (`ddof=1`).
3. No dispersion measure.

**Option chosen.** 2, treating the 731 days as a sample of the process that generated them, consistent with inferential use later.

**Rationale.** `ddof=1` is the convention for a sample and matches what a reader would reproduce in Excel with `STDEV.S`. The choice is stated because `STDEV.P` would differ.

**Evidence.** `plan.md` §4; `results/workflow/weather_summary.csv`; `src/workflow/02_describe.py` (to be written).

**Impact and reversibility.** Only the SD column. Reversible by re-running step 2; both values must not be mixed across files.

**What this does not license.** It does not license describing the SD as a standard error, and does not make category 4 estimable.

**Approved by.** Karlo (approved with the instruction to implement step 2).

**Follow-up.** Implemented in `src/workflow/02_describe.py`; superseded only by a later record.

---

### C-005 — `headline.csv` long format and explicit contrast label

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 2 instruction ("must label category 3 minus category 1 explicitly")
- **Status:** approved

**Decision.** `headline.csv` is written in long format with `metric`, `label`, `value`, `unit`, `note`. The difference row's label is `mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1)`, and the file describes it as an **unadjusted association**. Values are written unrounded; the difference is computed from unrounded means. No p-value and no confidence interval appear in this file.

**Context.** A wide table with a column called "difference" would be ambiguous about direction and about adjustment.

**Options considered.**
1. Wide one-row table.
2. Long table with an explicit label.
3. A Markdown-only headline.

**Option chosen.** 2.

**Rationale.** The label travels with the number into any copy or export, so the direction cannot be lost. Unrounded values allow an exact hand check.

**Evidence.** `plan.md` §4; `results/workflow/headline.csv`; `src/workflow/02_describe.py` (to be written).

**Impact and reversibility.** Presentation only; the underlying numbers come from `weather_summary.csv`.

**What this does not license.** It does not license calling the difference an effect, and it does not supply an interval or a test.

**Approved by.** Karlo (approved with the instruction to implement step 2).

**Follow-up.** Implemented in `src/workflow/02_describe.py`; the long format is in `results/workflow/headline.csv`.

---

### C-006 — Crude difference as point estimate only

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user decision on `plan.md` §13.1
- **Status:** approved

**Decision.** The unadjusted category-3 vs category-1 difference is reported as a point estimate only. No Welch confidence interval, no standard error and no test are computed for it.

**Context.** `plan.md` §13.1 left open whether to add a Welch interval; the plan's §4 text specifies the point estimate alone.

**Options considered.**
1. Point estimate only.
2. Point estimate plus Welch 95% CI.

**Option chosen.** 1, by explicit user decision.

**Rationale.** Keeps the primary result exactly as pre-specified and avoids a second, differently-assumptioned interval that could be preferred after seeing results.

**Evidence.** This conversation; `plan.md` §4 and §13.1; `results/workflow/headline.csv`.

**Impact and reversibility.** The headline has no interval. Adding one later would be a new choice and a new file, not an edit.

**What this does not license.** The point estimate alone does not support a claim of precision, and a large gap is not evidence of a causal effect.

**Approved by.** Karlo.

**Follow-up.** `headline.csv` carries `note = "unadjusted association; point estimate only"`.

---

### C-007 — Formula spelling and reference levels

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 3 instruction ("fit the exact planned model")
- **Status:** approved

**Decision.** The model is written as `cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed + C(mnth) + C(yr) + C(weekday) + holiday`. `mnth`, `yr` and `weekday` use patsy's default treatment coding with their first level as reference (1, 0, 0). `holiday` enters as numeric 0/1. No other term is added.

**Context.** The plan writes `C(weathersit, ref=1)`, which is not the documented patsy spelling; the reference levels for month, year and weekday are not stated at all.

**Options considered.**
1. `Treatment(reference=1)` and default references elsewhere.
2. Explicit reference levels for every factor.
3. Sum-to-zero coding.

**Option chosen.** 1, because it is the documented spelling and the default is deterministic.

**Rationale.** The weather coefficients are invariant to reparameterisation of the other factors, so this choice cannot change the reported contrast; stating it prevents the intercept being read as a baseline that it is not.

**Evidence.** `plan.md` §5; `src/workflow/03_model.py` (to be written); `results/workflow/coefficients.csv`.

**Impact and reversibility.** Intercept and factor-level interpretations only; weather estimates are unaffected.

**What this does not license.** It does not license changing reference categories in response to results (`plan.md` §7).

**Approved by.** Karlo (approved with the instruction to implement step 3).

**Follow-up.** Implemented in `src/workflow/03_model.py`; `coefficients.csv` records the reference in its note column.

---

### C-008 — HAC maxlags = 7 only

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user decision on `plan.md` §13.2
- **Status:** approved

**Decision.** Newey–West/HAC standard errors with `maxlags = 7` and the Bartlett kernel (the statsmodels default). No 14-lag sensitivity analysis is run or reported.

**Context.** `plan.md` §5 fixes `maxlags=7`; §13.2 left open whether to add a 14-lag check.

**Options considered.**
1. 7 lags only.
2. 7 lags plus a separated 14-lag robustness block.

**Option chosen.** 1, by explicit user decision.

**Rationale.** Staying exactly in specification avoids a second estimate that could be selected after seeing results.

**Evidence.** This conversation; `plan.md` §5 and §13.2; `results/workflow/coefficients.csv`; `results/workflow/model_summary.txt`.

**Impact and reversibility.** All reported standard errors and intervals. Adding a 14-lag block later would be a new, labelled addition.

**What this does not license.** HAC does not validate a linear model on a skewed count outcome, and 7 lags is not a claim that residual correlation is absent.

**Approved by.** Karlo.

**Follow-up.** `coefficients.csv` and `model_summary.txt` state `maxlags = 7` and the kernel.

---

### C-009 — z-based HAC confidence intervals

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user accepted the proposed default
- **Status:** approved

**Decision.** 95% confidence intervals use the normal (z) critical value, which is the statsmodels default for `cov_type="HAC"`, not a t critical value. The basis is written into `coefficients.csv` as `ci_basis` and into `model_summary.txt`.

**Context.** The plan requires 95% CIs but does not state the reference distribution; statsmodels chooses normal by default under HAC, and a silent default would be an undeclared analytical choice.

**Options considered.**
1. Normal (z) intervals.
2. t intervals with `use_t=True`.

**Option chosen.** 1, accepted as the proposed default.

**Rationale.** It is what the specified software produces without an extra override, and the choice is now visible. With n = 731 and ~25 parameters the numerical difference from t is small, but the basis must still be stated.

**Evidence.** This conversation; `results/workflow/coefficients.csv`; `src/workflow/03_model.py` (to be written).

**Impact and reversibility.** Interval width only; the point estimates are unchanged.

**What this does not license.** It does not license treating the intervals as exact, and does not resolve the linear-model limitations.

**Approved by.** Karlo.

**Follow-up.** Do not switch to t quietly; that would supersede this record.

---

### C-010 — Breusch–Godfrey at 7 lags; DW on date order

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user accepted the proposed default
- **Status:** approved

**Decision.** The Breusch–Godfrey test uses `nlags = 7`, matching the HAC window. The Durbin–Watson statistic is computed on residuals ordered by date.

**Context.** `plan.md` §6 requires both diagnostics but fixes neither the lag order nor the ordering.

**Options considered.**
1. `nlags = 1` (statsmodels default).
2. `nlags = 7`.
3. Several lag orders.

**Option chosen.** 2, accepted as the proposed default.

**Rationale.** A single lag order that matches the HAC window is easier to interpret than a scan, and reporting several would invite selection.

**Evidence.** This conversation; `results/workflow/diagnostics.md`; `src/workflow/03_model.py` (to be written).

**Impact and reversibility.** Diagnostic text only; no model change.

**What this does not license.** A non-significant test does not prove independence, and a significant one does not license changing the model.

**Approved by.** Karlo.

**Follow-up.** State both the lag order and the ordering next to the statistics.

---

### C-011 — Residual diagnostic plots saved as PNG

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user decision on `plan.md` §13.4
- **Status:** approved

**Decision.** `03_model.py` writes `results/workflow/residuals_vs_fitted.png` and `results/workflow/residuals_vs_date.png`, in addition to the numbers in `diagnostics.md`.

**Context.** `plan.md` §6 requires the two residual patterns; §13.4 left open whether to save plots.

**Options considered.**
1. Text and binned tables only.
2. Save PNGs as well.

**Option chosen.** 2, by explicit user decision.

**Rationale.** Patterns that the plan asks to be examined are easier to judge visually, and a saved figure is auditable in a way a verbal claim is not.

**Evidence.** This conversation; `results/workflow/residuals_vs_fitted.png`; `results/workflow/residuals_vs_date.png`; `results/workflow/manifest.csv`.

**Impact and reversibility.** Two extra outputs; no effect on estimates.

**What this does not license.** The plots are reported, not used to select a different specification (`plan.md` §6, §7).

**Approved by.** Karlo.

**Follow-up.** Both figures listed in the manifest with hashes.

---

### C-012 — Influence and extreme-value reporting rules

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 3 instruction (plan §6 diagnostics)
- **Status:** approved

**Decision.** `diagnostics.md` reports the number of observations with Cook's D above `4/n`, the five largest Cook's D values with their dates, the five largest and five smallest `cnt` days, the minimum fitted value, and the number of negative fitted values. Nothing is removed, trimmed or re-weighted.

**Context.** `plan.md` §6 requires influence of extreme `cnt` values to be reported but not acted on; it does not define "extreme".

**Options considered.**
1. Report all rows above a fixed Cook's D threshold.
2. Report top/bottom five outcome days as well.
3. Formal outlier tests.

**Option chosen.** 1 and 2.

**Rationale.** A rule-free "top five" is transparent and avoids a significance test that would imply a decision rule. Cook's `4/n` is a conventional screening value, stated as such.

**Evidence.** `plan.md` §6; `results/workflow/diagnostics.md`; `src/workflow/03_model.py` (to be written).

**Impact and reversibility.** Reporting only; the model is unchanged.

**What this does not license.** No row may be dropped because of this report, and no claim that flagged days are data errors.

**Approved by.** Karlo (approved with the instruction to implement step 3).

**Follow-up.** Implemented in `src/workflow/03_model.py` and written to `diagnostics.md`.

---

### C-013 — Figure design rules

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 4 instruction
- **Status:** approved

**Decision.** `weather_means.png` uses bars for categories 1–3 with `n` annotated, a zero baseline, and an empty labelled slot for category 4 reading `n = 0, mean undefined`. `daily_rentals.png` plots daily `cnt` against date with category-3 days overlaid as a distinct marker. Matplotlib uses the headless `Agg` backend, a fixed figure size and 150 dpi.

**Context.** The figures must not imply an estimate for category 4, must not exaggerate differences through a truncated axis, and should make the sparse, clustered category 3 visible.

**Options considered.**
1. Bars with a truncated y-axis and no counts.
2. Bars from zero with counts and an explicit empty category-4 slot.
3. A box plot instead of bars.

**Option chosen.** 2, plus the category-3 overlay on the time series.

**Rationale.** Zero baseline and printed counts prevent visual exaggeration; the empty slot is the only honest way to show a category with no days.

**Evidence.** `plan.md` §4, §9.3; `results/workflow/weather_means.png`; `results/workflow/daily_rentals.png`.

**Impact and reversibility.** Presentation only.

**What this does not license.** The figures show unadjusted means and must not be captioned as adjusted or causal.

**Approved by.** Karlo (approved with the instruction to implement step 4).

**Follow-up.** Implemented in `src/workflow/04_plot.py`; both figures listed in the manifest.

---

### C-014 — Manifest assembled by step 4

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — workflow instruction (`results/workflow/manifest.csv`)
- **Status:** superseded

**Decision.** `04_plot.py` writes `manifest.csv` after verifying that every expected output exists, with columns `output_path, produced_by, kind, rows, bytes, sha256, created_utc, note`. It excludes itself (self-reference) and excludes `results/checks/manual_checks.xlsx`, which is not this project's artefact.

**Context.** The manifest must map every output to the script that produced it, but no fifth script was authorised.

**Options considered.**
1. Each script appends its own rows.
2. Step 4 assembles the whole manifest.
3. A separate manifest script.

**Option chosen.** 2, because step 4 is last and can verify completeness in one pass.

**Rationale.** One writer avoids partial or duplicated rows. The cost is that re-running an earlier step requires re-running step 4; that is stated in the file.

**Evidence.** This conversation; `results/workflow/manifest.csv`.

**Impact and reversibility.** Traceability only. A missing or stale row is detectable by hash.

**What this does not license.** The manifest does not verify that a number is correct, only which script wrote which file.

**Approved by.** undecided (proposed).

**Follow-up.** Confirm before step 4.

**Superseded by.** C-018 — the manifest is now updated by every step, not only by step 4. The historical record above is left as written.

---

### C-015 — Excel verification deferred and manual

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user decision on `plan.md` §13.3 and §11
- **Status:** approved

**Decision.** No `results/verification_for_excel.csv` is produced. Karlo will check the raw data directly in Excel. `plan.md` §11 is left unchanged, so its promise of that file is a documented gap rather than a satisfied requirement.

**Context.** `plan.md` §11 requires an Excel reproduction of mean(3) − mean(1); §13.3 left the hand-off format open.

**Options considered.**
1. Raw category-1/3 subset.
2. Pre-computed summary.
3. Both.
4. No file; manual check from the raw file.

**Option chosen.** 4, by explicit user decision.

**Rationale.** The check can be done from `data/raw/day.csv` directly, so no derived extract is needed. Removing the file avoids a second, potentially divergent, copy of the outcome data.

**Evidence.** This conversation; `plan.md` §11 and §13.3; `results/workflow/headline.csv` for the figure to be checked.

**Impact and reversibility.** The verification path is manual and outside the manifest. It can be reinstated later as a new choice.

**What this does not license.** It does not license claiming that the Excel check was scripted, and the manual result must not be reported as a script output.

**Approved by.** Karlo.

**Follow-up.** Record the manual check result, with date, in `evidence/` when it is done.

---

### C-016 — Supervised implementation only

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — user decision on workflow scope
- **Status:** approved

**Decision.** Steps 01–04 are the supervised run only. The autonomous twin (`plan.md` §10 step 3), the implementation comparison (step 4) and the two-implementation verification are deferred until separately approved.

**Context.** `plan.md` §11 makes two independent implementations the core verification device.

**Options considered.**
1. Supervised run only, verification deferred.
2. Supervised run plus Excel hand-off.
3. Full plan §10–§11.

**Option chosen.** 1, by explicit user decision.

**Rationale.** The user chose to proceed with one implementation and verify by hand in Excel; recording the deferral prevents the eventual write-up from implying a cross-implementation check that never happened.

**Evidence.** This conversation; `plan.md` §10, §11.

**Impact and reversibility.** The verification claim in any write-up is weakened to "single implementation, manually spot-checked". Deferred work can be added later.

**What this does not license.** It does not license describing the results as independently replicated.

**Approved by.** Karlo.

**Follow-up.** Any write-up must state the verification actually performed.

---

### C-017 — Run identity and logging

- **Date/time:** 2026-12-02, ~21:00 local
- **Session / prompt:** S6 — step 1 instruction ("log counts and decisions")
- **Status:** approved

**Decision.** Every output records the generating script, a UTC timestamp, the input SHA-256, and Python/pandas/numpy versions. No randomness is used anywhere, so no seed is set and none is invented. Standard output is the run record; failures go to stderr with a non-zero exit. The repository has no VCS commit to record.

**Context.** `AGENTS.md` requires fixed seeds where randomness is involved and a named script for every number; `plan.md` §10 requires run identity anchored to the input hash.

**Options considered.**
1. Rely on conversation history.
2. Write identity into each artefact and log.
3. Add a separate run-log file.

**Option chosen.** 2.

**Rationale.** Identity travels with the artefact. A separate run log would be another file to keep in sync.

**Evidence.** `results/workflow/prepare_log.md`; `results/workflow/model_summary.txt`; `plan.md` §12.

**Impact and reversibility.** Provenance only.

**What this does not license.** A timestamp is not proof of correctness, and "no seed" must not be read as "no stochastic element" if randomness is added later without a new record.

**Approved by.** Karlo.

**Follow-up.** If any later step introduces randomness, it needs a new record with a fixed seed.

---

### C-018 — Incremental manifest updates via a shared helper

- **Date/time:** 2026-12-02, ~21:15 local
- **Session / prompt:** S6 — step 2 instruction ("update the manifest")
- **Status:** approved
- **Supersedes:** C-014

**Decision.** `results/workflow/manifest.csv` is rewritten at the end of **each** step by a shared helper, `src/workflow/_manifest.py`, from a fixed registry of expected outputs. It lists only outputs that exist at that moment, with producer, kind, row count (CSV), bytes, SHA-256 and UTC modification time. It never lists itself.

**Context.** C-014 assumed step 4 would assemble the whole manifest once. Step 2 was instructed to update the manifest, which would have left either a stale manifest or duplicated append logic in every script.

**Options considered.**
1. Keep C-014: assemble only in step 4.
2. Each script appends its own rows to an existing file.
3. Each script calls a shared helper that rewrites the manifest from a registry.

**Option chosen.** 3.

**Rationale.** One writer and one format; idempotent on re-run; no partial or duplicated rows. The manifest is never stale for anything already produced. The cost is that a not-yet-run step's outputs are simply absent, not marked "pending" — absence means "not produced", not "not part of the workflow".

**Evidence.** `src/workflow/_manifest.py`; `results/workflow/manifest.csv`; `src/workflow/02_describe.py`.

**Impact and reversibility.** Step 4 now calls the helper instead of assembling the file. Reverting is a code change and a manifest rewrite; no result depends on it.

**What this does not license.** A manifest row is provenance, not correctness; and a missing row must not be read as a withdrawn output.

**Approved by.** Karlo (instruction to update the manifest at step 2).

**Follow-up.** Steps 3 and 4 call `update_manifest()` after writing their outputs.

---

### C-019 — Residual-pattern summaries in fixed bins

- **Date/time:** 2026-12-02, ~21:30 local
- **Session / prompt:** S6 — step 3 instruction (explain diagnostics)
- **Status:** approved

**Decision.** `diagnostics.md` reports mean residuals in **10 quantile bins of fitted values** and by **calendar quarter**, in addition to the two scatter plots. The bin counts are fixed before fitting and do not depend on the results.

**Context.** `plan.md` §6 asks for residual patterns, but 731 points in a scatter plot do not yield quotable numbers, and any smoothing choice could be tuned after seeing the shape.

**Options considered.**
1. Scatter plots only.
2. Fixed-count quantile bins plus scatter plots.
3. A rolling mean of residuals with a chosen window.

**Option chosen.** 2.

**Rationale.** Bins are deterministic, equal-count and stated in the file; quarters match the seasonal structure the model controls only at month level. Neither can be adjusted to make a pattern disappear.

**Evidence.** `results/workflow/diagnostics.md` §3; `src/workflow/03_model.py`.

**Impact and reversibility.** Presentation of residuals only; no estimate changes.

**What this does not license.** A flat binned mean does not prove the mean function is correct, and a bump does not license changing the specification.

**Approved by.** Karlo (approved with the instruction to implement step 3).

**Follow-up.** Bin counts and quarter definition are stated in `diagnostics.md`.

---

## Plan decisions: status

Items from `plan.md` §13 and §11, with their current status. Decided items point
to the record that settles them; deferred items remain open and must not be
inferred from later output.

| Ref | Item | Status |
|---|---|---|
| plan.md §13.1 | 95% CI for the unadjusted category-3 vs category-1 difference | **decided** — C-006: point estimate only |
| plan.md §13.2 | `maxlags=14` HAC robustness check | **decided** — C-008: 7 lags only |
| plan.md §13.3 | Excel hand-off format | **deferred** — C-015: manual check, no file produced |
| plan.md §13.4 | Diagnostic plots as PNGs | **decided** — C-011: save PNGs |
| plan.md §11 | Two-implementation verification and comparison | **deferred** — C-016: supervised run only |
| data/README.md §7.1 | How to treat the `season` label conflict (leave unused vs adopt upstream labels) | **deferred** — unchanged; `season` remains excluded |

None of these was decided by seeing results. The three closed items were settled
before step 1 was run; the deferred ones stay open and are not to be inferred from
later output.
