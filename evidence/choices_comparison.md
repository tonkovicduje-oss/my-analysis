# Choices comparison

Comparison-specific decisions, recorded separately from
`evidence/choices_workflow.md`. The supervised run's choice log is preserved
unchanged; this file does not renumber or alter C-001 to C-019.

## How to use this file

- One record per comparison choice. The record is written after the choice was
  approved, but it points to the saved evidence that existed when the choice was
  applied.
- `approved` means the choice is in force for the comparison. No choice here
  changes either completed run.
- Every quantitative statement points to a file under `results/comparison/` and
  names the script that produced it, or to a saved provenance log.
- The six quoted claims are user-supplied chat excerpts, not quotations from
  saved result files. That status is itself a choice (CC-004).

## Choice index

| Id | Date | Session | Short title | Status | Supersedes |
|---|---|---|---|---|---|
| CC-001 | 2026-12-03 | Comparison | Core comparison only; no extra analysis to force verdicts | approved | - |
| CC-002 | 2026-12-03 | Comparison | Align coefficients by term name; compute actual differences | approved | - |
| CC-003 | 2026-12-03 | Comparison | Verify HAC correction from scripts and installed statsmodels | approved | - |
| CC-004 | 2026-12-03 | Comparison | Treat six claims as user-supplied chat excerpts | approved | - |
| CC-005 | 2026-12-03 | Comparison | Preserve both runs; record mismatches rather than repair | approved | - |
| CC-006 | 2026-12-03 | Comparison | Holiday: limited variation, not established weak identification | approved | - |
| CC-007 | 2026-12-03 | Comparison | Keep agent checks distinct from Karlo's manual verification | approved | - |
| CC-008 | 2026-12-04 | Comparison | Record the provider/model switch and the free-limit interruption | approved | - |
| CC-009 | 2026-12-03 | Comparison | Treat instruction snapshots as post-workflow evidence | approved | - |
| CC-010 | 2026-12-03 | Comparison | Concise output set under `results/comparison/` | approved | - |

---

## CC-001 - Core comparison only

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Compare the saved outputs of the two completed runs. Do not refit
either model, remove observations, add leave-one-out or DFBETA calculations,
add HAC-correction or t-sensitivity tables, or add optional figures. Record an
unsupported claim as unsupported.

**Context.** The user approved a core comparison and said that no extra
analysis is needed to force a verdict. The two runs already store the estimates,
standard errors, intervals and diagnostics needed to compare them.

**Options considered.**
1. Core file-to-file comparison plus a claim review.
2. Add leave-one-out, HAC sensitivity, t-based intervals or refits.
3. Write a narrative without checking the saved values.

**Option chosen.** 1.

**Rationale.** The saved files answer the agreement questions. Option 2 would
create new results, change the evidentiary scope and exceed the approved task.
Option 3 would not verify the numbers.

**Evidence.** `results/comparison/README.md` (Non-goals);
`results/comparison/comparison.md` sections 1 and 13;
`results/comparison/claims_review.md`. Tables produced by
`src/comparison/01_compare.py`; documents by
`src/comparison/02_write_documents.py`.

**Impact and reversibility.** Read-only. No estimate, standard error, interval
or diagnostic changes. The choice can be reversed only by a new, separately
approved analysis, not by editing these outputs.

**What this does not license.** The absence of a sensitivity table is not
evidence that the reported intervals are correct. Where no benchmark is saved,
the claim remains "not established", not "false".

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-002 - Align coefficients by term name and compute actual differences

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Align the two coefficient tables by **term name**, not row order.
Compute differences from the saved full-precision values. Call a difference
rounding only when it is no larger than the coarser file's display unit;
otherwise report it as different.

**Context.** The user required actual differences and explicitly warned against
assuming equality or classifying every difference as rounding without checking.

**Options considered.**
1. Compare by row order.
2. Compare by term name with a display-precision tolerance.
3. Compare displayed values only.

**Option chosen.** 2.

**Rationale.** Row order can differ without any numerical difference. Full
precision avoids false rounding. An explicit tolerance makes every
classification auditable.

**Evidence.** `results/comparison/coefficients_comparison.csv` and
`results/comparison/comparison_summary.csv`, both produced by
`src/comparison/01_compare.py`. Result: 25 of 25 terms exact on estimate, HAC
standard error, statistic, p-value and both confidence limits; maximum absolute
difference 0.0 on every field. `comparison.md` sections 1 and 5.

**Impact and reversibility.** Presentation and audit only; no estimate changes.

**What this does not license.** Exact equality of unrounded values beyond the
stored precision, or equality of quantities that one run does not store.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-003 - Verify the HAC correction from scripts and installed statsmodels

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Verify the finite-sample correction from each fit call and the
installed statsmodels implementation. Separate the computation from the prose
claim. Do not infer the setting from prose alone, and do not change either run.

**Context.** The autonomous run's prose says the correction is on, but the user
asked for the actual setting to be verified.

**Options considered.**
1. Trust the autonomous prose.
2. Infer the setting from identical standard errors.
3. Inspect both fit calls and the installed statsmodels HAC branch.

**Option chosen.** 3, with 2 as a consistency check.

**Rationale.** Prose can be wrong. Identical standard errors show the two runs
computed the same thing, but they do not identify the setting by themselves.
The installed source and the call sites do.

**Evidence.** `results/comparison/model_specification.csv` and
`results/comparison/documentation_issues.csv` (D-001 to D-004), produced by
`src/comparison/01_compare.py`. The installed statsmodels 0.15.0 HAC branch uses
`use_correction = kwds.get("use_correction", False)`; neither fit call passes
`use_correction`. The autonomous file contradicts itself:
`results/autonomous/model_fit.txt` line 21 says correction on, line 78 says off.
`comparison.md` section 4.

**Impact and reversibility.** Identifies a documentation error with no numerical
effect. The original files are unchanged.

**What this does not license.** A claim that corrected HAC intervals would be
wider or narrower. No corrected-HAC estimate was made.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-004 - Treat the six claims as user-supplied chat excerpts

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Treat the six quoted claims as user-supplied chat excerpts, not
quotations from either run's saved result files. Test each against the saved
outputs and record the source limitation.

**Context.** The exact claim wording is not stored in either result set. The user
explicitly asked that the claims not be presented as saved quotations.

**Options considered.**
1. Present the claims as quotations from the saved results.
2. Present them as user-supplied excerpts and review the evidence.
3. Ignore the claims.

**Option chosen.** 2.

**Rationale.** Option 1 would misattribute the wording. Option 3 would omit the
requested review. Option 2 preserves the distinction between claim and evidence.

**Evidence.** `results/comparison/claims_review.md`, produced by
`src/comparison/02_write_documents.py`; `comparison.md` section 10.

**Impact and reversibility.** The claim verdicts are evidence reviews, not
corrections of saved text.

**What this does not license.** Attributing the wording to either run, or
treating a claim as verified because it appears in the project record.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-005 - Preserve both runs; record mismatches rather than repair

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Preserve both completed runs unchanged. Record documentation
errors, provenance mismatches and proposed corrected wording; do not repair the
originals.

**Context.** The user required that neither run be modified, that no model be
rerun and that completed evidence be preserved. The comparison found one genuine
documentation error and one stale manifest hash.

**Options considered.**
1. Repair the autonomous prose and the stale hash.
2. Record both findings and leave the originals untouched.
3. Ignore the findings.

**Option chosen.** 2.

**Rationale.** Repairing would destroy the provenance of the completed runs and
would violate the read-only instruction. Ignoring the findings would hide
genuine defects.

**Evidence.** `results/comparison/hashes_before_after.csv` (all tracked files
unchanged), `results/comparison/manifest_verification.csv` (55 of 57 references
match; 2 mismatches are the same `logs/07_final_verify.log` file) and
`results/comparison/documentation_issues.csv` (D-001 to D-009), all produced by
`src/comparison/01_compare.py`.

**Impact and reversibility.** The originals remain as completed. The stale hash
and the incorrect prose remain in place, documented with proposed wording.

**What this does not license.** Treating the stale hash as verification of the
current log, or treating a proposed correction as already applied.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-006 - Holiday: limited variation, not established weak identification

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Describe holiday as having limited information or variation where
the saved data support it. Do not treat the inclusion of holiday in `plan.md` as
evidence that "weak identification" has been established.

**Context.** The user asked for this distinction. The saved data have 21 holiday
days, 15 of them Mondays and 6 non-Monday; with weekday fixed effects, only the
non-Monday holidays provide independent variation.

**Options considered.**
1. State that holiday is weakly identified because it is in the plan.
2. State that holiday has limited independent variation and an imprecise
   estimate, while noting that the design is full rank and the interval excludes
   zero.
3. State that holiday has no association.

**Option chosen.** 2.

**Rationale.** Full rank means the term is not exactly collinear. The interval
excludes zero, so "no information" is too strong. But six non-Monday holidays
are limited independent variation, and the estimate is imprecise.

**Evidence.** `results/comparison/claims_review.md` Claim 3, produced by
`src/comparison/02_write_documents.py`; `results/comparison/coefficients_comparison.csv`
and `results/comparison/comparison_summary.csv`, produced by
`src/comparison/01_compare.py`; `results/autonomous/holiday_weekday.csv` and
`results/autonomous/design_checks.md` for the weekday composition.

**Impact and reversibility.** Wording only; no re-estimation.

**What this does not license.** A claim that holiday has no association, that the
term is unidentified, or that the plan's inclusion proves weak identification.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-007 - Keep agent checks distinct from Karlo's manual verification

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Keep agent-performed checks separate from Karlo's manual
verification, Checks 1 to 10. Do not describe the manual checks as independent
Excel recalculations when they are document or visual reviews.

**Context.** The user said the manual checks include different types of review.
Only Check 7 independently recomputes a headline from raw data.

**Options considered.**
1. Merge all checks into one list.
2. Separate agent checks from manual checks and state what each type establishes.
3. Omit the manual checks.

**Option chosen.** 2.

**Rationale.** Merging would overstate the independence of the evidence. Omitting
the manual checks would hide the user's review.

**Evidence.** `results/comparison/verification_ledger.md`, produced by
`src/comparison/02_write_documents.py`; `verification.md` is user-authored and is
not an agent output.

**Impact and reversibility.** Clarifies the evidentiary status of each check.

**What this does not license.** Treating an agent check as user verification, or
treating a visual review as an independent recalculation.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-008 - Record the provider/model switch and the free-limit interruption

- **Date:** 2026-12-04
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Record the project's one explicit provider/model switch and the
free-usage-limit interruption. State exactly what the session metadata shows and
do not invent a model change that is not recorded.

**Context.** The project's saved files record DeepSeek V4.1 Flash Free for both
runs, but the comparison was interrupted by a free-usage limit. The user asked
for the provider/model change and its point to be recorded.

**Options considered.**
1. State that no change occurred because the saved project files only name
   DeepSeek.
2. Inspect the read-only OpenCode session metadata for an explicit switch event.
3. Invent a plausible change from the free-limit message.

**Option chosen.** 2, and record the interruption separately from the switch.

**Rationale.** The session metadata contains one `model-switched` event. It is
the authoritative record of the switch. The project files are silent about it.
Option 3 would invent details that are not saved.

**Evidence.** `prompts/model_call_log_comparison.md`; the OpenCode session store
(read-only) records the switch in the `Project Setup` session
(`ses_dc807af1affecR3SEGOB5t2A4E`) at 2026-12-02T18:17:13.731Z: previous
`big-pickle` / `opencode` / variant `default`, new
`deepseek-v4.1-flash-free` / `opencode`, immediately before the first project
prompt at 18:17:13.818Z. The `/models` command at 18:15:50.723Z was handled by
`big-pickle`. All later project sessions, including the supervised run, the
autonomous run and the comparison, record `deepseek-v4.1-flash-free` /
`opencode`. The comparison session
(`ses_dc35990bbffenyjxSHiT7uaptN`) recorded `provider.free-limit` errors at
2026-12-03T16:34:51Z, 2026-12-03T16:45:56Z and 2026-12-03T20:45:03Z; the
per-message model ID before and after the interruption is unchanged.

**Impact and reversibility.** Provenance record only; no analysis effect. The
switch predates the first project prompt, so it is not a difference between the
supervised and autonomous runs.

**What this does not license.** A claim that the model changed during the
comparison, or that the free-limit error was itself a model switch. No build or
version string is exposed, so none is asserted.

**Approved by.** Karlo, in the continuation prompts of 2026-12-03 and 2026-12-04.

---

## CC-009 - Treat instruction snapshots as post-workflow evidence

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Treat `evidence/instructions_before_workflow.md` and
`evidence/plan_before_workflow.md` as post-workflow snapshots, not as evidence
of the instructions or plan as they stood before the supervised run.

**Context.** The filenames suggest pre-workflow captures. The timestamps show
they were created after the workflow and after `plan.md` was last modified.

**Options considered.**
1. Cite the snapshots as pre-run evidence.
2. Cite them with the timestamp limitation.
3. Ignore them.

**Option chosen.** 2.

**Rationale.** The files are genuine copies, but their creation time is after the
workflow. Citing them as pre-run evidence would overstate what they establish.

**Evidence.** `evidence/SNAPSHOT_LIMITATION.md`;
`results/comparison/comparison.md` section 10, produced by
`src/comparison/02_write_documents.py`; `prompts/session_log.md`.

**Impact and reversibility.** Limits claims about what was agreed before the
supervised run. The files themselves are preserved unchanged.

**What this does not license.** Using the snapshots to prove the pre-run
instructions or plan, or treating their filenames as timestamps.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.

---

## CC-010 - Concise output set under `results/comparison/`

- **Date:** 2026-12-03
- **Session:** Comparison & Review
- **Status:** approved

**Decision.** Save a concise, navigable comparison under `results/comparison/`,
plus this choice log and separate comparison session logs. Do not overwrite
prior logs and do not add optional figures.

**Context.** The user asked for a concise output set that is easy to navigate,
with a comparison summary, numerical tables, a claim review and provenance/check
records.

**Options considered.**
1. One large report with every calculation inline.
2. A small set of linked documents and machine-readable tables.
3. Many separate files, including optional figures.

**Option chosen.** 2.

**Rationale.** Linked documents keep the narrative readable; the tables keep
every number traceable; omitting optional figures keeps the set small.

**Evidence.** `results/comparison/README.md` and
`results/comparison/manifest.csv`, produced by
`src/comparison/02_write_documents.py`. The manifest lists 17 files (it does
not list itself); with `manifest.csv`, the directory contains 18 files. Each
manifest row names its producing script and SHA-256. `results/comparison/run_log.md`
records the commands and environment.

**Impact and reversibility.** 18 comparison output files. No file in either
completed run was modified; `results/comparison/hashes_before_after.csv` records
the before/after hashes.

**What this does not license.** Treating this comparison as the final report.
The final report was not started.

**Approved by.** Karlo, in the comparison approval prompt of 2026-12-03.
