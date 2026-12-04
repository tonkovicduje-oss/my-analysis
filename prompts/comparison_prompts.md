# Comparison session prompts - 2026-12-03 to 2026-12-04

These are the user messages in the `Comparison & Review` session
(`ses_dc35990bbffenyjxSHiT7uaptN`), extracted from the local OpenCode session
store. They are preserved as stored, not reconstructed. The provider/model
record is in `prompts/model_call_log_comparison.md`; the responses are in
`prompts/comparison_responses.md`.

The session began in Plan mode. Prompt 1 asked for a proposal only. Prompt 2
approved the proposal and switched the agent to build mode. Prompts 3-5 are the
same continuation request, repeated after the free-usage limit.

## Prompt 1 - initial comparison request

- **Date (UTC):** 2026-12-03T16:04:30.419Z
- **Agent mode:** plan
- **Model:** `opencode` / `deepseek-v4.1-flash-free`

```text
Both analyses are complete. You may now read both runs.

Read plan.md and the recorded approved decisions, then compare:
- src/workflow/ and results/workflow/
- src/autonomous/ and results/autonomous/

Propose a comparison of:
1. Input data, sample sizes and exclusions.
2. Weather-category counts, means and the crude 3-minus-1 gap.
3. Model formulas and reference categories.
4. HAC settings, finite-sample correction and z-based intervals.
5. Full-precision coefficients, standard errors and confidence intervals.
6. Diagnostics, figures and interpretations.
7. Implementation choices and differences in instructions.

Review these specific claims:
- Whether the evidence supports "one day drives much of the
  category-3 result", rather than simply identifying an influential day.
- Whether "HAC intervals are too narrow" is justified or needs qualification.
- Whether "holiday is weakly identified" is justified.
- Whether residual SD around 801 versus residual standard error
  814.510 reflects different denominators rather than disagreement.
- The differing descriptions of the largest standardized residual.
- Whether Readme.txt actually supports the Hurricane Sandy statement.

Note that the autonomous daily-rentals graph does not highlight
category-3 days, unlike the supervised graph.

Compare saved full-precision values, not rounded chat summaries.
Keep agent-performed checks distinct from my Excel verification.

Do not modify either run, rerun models, remove observations,
or investigate timestamps alone.

Propose the comparison and files to save under results/comparison/.
Do not execute the comparison scripts or write files yet.
Wait for approval.
```

## Prompt 2 - approval and build instruction

- **Date (UTC):** 2026-12-03T16:15:24.694Z
- **Agent mode:** build
- **Model:** `opencode` / `deepseek-v4.1-flash-free`

```text
Proceed with the core comparison, with these decisions:

1. Compare the saved data summaries, model specifications,
   coefficients, uncertainty estimates, diagnostics and interpretations.
   Keep the output set concise and easy to navigate.

2. Do not add leave-one-out calculations, HAC correction/t sensitivity
   tables, model refits or optional figures. Record unsupported claims
   as unsupported; no extra analysis is needed to force a verdict.

3. Align coefficient tables by term name, not row order.
   Calculate and report actual differences. Do not assume equality
   or classify every difference as rounding without checking.

4. Verify the actual HAC correction setting using each script and
   the installed implementation. Clearly separate computation from
   incorrect prose. Do not change either original run.

5. Describe holiday as having limited information or variation where
   supported. Do not treat its inclusion in plan.md as evidence that
   "weak identification" has been established.

6. Treat the quoted claims as user-supplied chat excerpts.
   Do not present them as quotations from saved result files.
   Record the limits of the available instruction snapshots when
   discussing what was agreed before each run.

7. Check the files referenced by both manifests, not just the
   manifest files themselves. Preserve both completed runs unchanged.

8. You may write new files only within src/comparison/ and
   results/comparison/, plus a new evidence/choices_comparison.md
   and separate comparison session logs. Do not overwrite prior logs.

9. Keep agent-performed checks distinct from my manual verification.
   Checks 1–10 include different types of review; they are not all
   independent Excel calculations.

Create a comparison summary, numerical comparison tables,
a claim-review document, and supporting provenance/check records.
Record genuine documentation errors and proposed corrected wording.

Run the comparison, report the findings and saved paths, then stop.
Do not start the final report or modify earlier outputs.
```

## Prompts 3-5 - continuation after the free-usage limit

- **Dates (UTC):** 2026-12-03T16:45:56.711Z; 2026-12-03T20:45:03.556Z;
  2026-12-04T19:51:14.028Z
- **Agent mode:** build
- **Model:** `opencode` / `deepseek-v4.1-flash-free`

The text was identical each time:

```text
Continue the comparison task interrupted by the free usage limit.

First inspect what is already completed in src/comparison/ and
results/comparison/. Follow my last approved comparison instructions
and finish only the remaining work.

Do not rerun either analysis, modify supervised or autonomous
outputs, or overwrite completed evidence unnecessarily.

Record the provider/model change and the point where it occurred.
Do not invent missing session details.

Finish the comparison, report the findings and saved file paths,
then stop. Do not start the final report.
```

The first two repetitions returned the provider's free-usage-limit error. The
third repetition resumed the work on 2026-12-04.
