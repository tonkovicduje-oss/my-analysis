"""Step 02 - write the comparison summary and supporting documents.

Reads the tables produced by 01_compare.py and writes Markdown documents plus
the comparison manifest. No model is fitted and no original file is modified.
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

import _common as c

SECOND_STARTED = c.utcnow()


def clean(value) -> str:
    if value is None:
        return ""
    try:
        if value != value:  # NaN
            return ""
    except TypeError:
        pass
    return str(value).replace("|", "\\|").replace("\n", " ")


def table(headers, rows) -> str:
    out = ["| " + " | ".join(headers) + " |"]
    out.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in rows:
        out.append("| " + " | ".join(clean(x) for x in row) + " |")
    return "\n".join(out)


def full(x) -> str:
    if x is None:
        return "not stored"
    try:
        if x != x:
            return "not stored"
    except TypeError:
        return str(x)
    return repr(float(x))


def num(x, nd=4) -> str:
    if x is None:
        return "not stored"
    try:
        if x != x:
            return "not stored"
    except TypeError:
        return str(x)
    if isinstance(x, str):
        return x
    return f"{x:,.{nd}f}"


def sci(x) -> str:
    if x is None:
        return "not stored"
    try:
        if x != x:
            return "not stored"
    except TypeError:
        return str(x)
    return f"{x:.3e}"


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)

    summary = pd.read_csv(c.OUT / "comparison_summary.csv")
    inputs = pd.read_csv(c.OUT / "inputs_and_sample.csv")
    spec = pd.read_csv(c.OUT / "model_specification.csv")
    weather = pd.read_csv(c.OUT / "weather_categories.csv")
    coef = pd.read_csv(c.OUT / "coefficients_comparison.csv")
    diag = pd.read_csv(c.OUT / "diagnostics_comparison.csv")
    resid = pd.read_csv(c.OUT / "residual_scale_reconciliation.csv")
    infl = pd.read_csv(c.OUT / "influence_comparison.csv")
    issues = pd.read_csv(c.OUT / "documentation_issues.csv")
    mv = pd.read_csv(c.OUT / "manifest_verification.csv")
    hashes = pd.read_csv(c.OUT / "hashes_before_after.csv")
    env = pd.read_csv(c.OUT / "run_environment.csv")

    smap = dict(zip(summary["metric"], summary["value"]))
    def sval(key):
        return smap.get(key, "")

    def sf(key, default=None):
        try:
            return float(smap[key])
        except (KeyError, TypeError, ValueError):
            return default

    n_terms = int(sf("terms_compared", len(coef)))
    n_exact = int(sf("terms_all_six_fields_exact", 0))
    max_est = sf("max_abs_estimate_difference", 0.0)
    max_se = sf("max_abs_std_err_difference", 0.0)
    max_stat = sf("max_abs_statistic_difference", 0.0)
    max_p = sf("max_abs_p_value_difference", 0.0)
    max_lo = sf("max_abs_ci_low_difference", 0.0)
    max_hi = sf("max_abs_ci_high_difference", 0.0)
    weather_max = sf("weather_shared_field_max_abs_difference", 0.0)
    gap_wf = sf("crude_gap_workflow")
    gap_au = sf("crude_gap_autonomous")
    gap_diff = sf("crude_gap_absolute_difference", 0.0)
    n_rows = int(sf("n_rows", 0))
    n_cols = int(sf("n_columns", 0))
    model_n = int(sf("model_n", 0))
    model_k = int(sf("model_k", 0))
    df_resid = int(sf("df_resid", 0))
    design_rank = int(sf("design_rank", 0))
    cat3 = int(sf("category3_days", 0))
    cat4 = int(sf("category4_days", 0))
    maxlags = int(sf("hac_maxlags", 0))
    cooks_threshold = sf("cooks_d_4_over_n_threshold", 0.0)
    cooks_above = int(sf("cooks_d_days_above_4_over_n", 0))
    top_cook_date = sval("largest_cooks_d_date")
    top_cook_cnt = int(float(sval("largest_cooks_d_cnt")))
    top_cook_cat = int(float(sval("largest_cooks_d_weathersit")))
    top_abs_date = sval("largest_abs_std_resid_date")
    top_abs_cnt = int(float(sval("largest_abs_std_resid_cnt")))
    top_abs_cat = int(float(sval("largest_abs_std_resid_weathersit")))
    hol_days = int(sf("holiday_days", 0))
    hol_monday = int(sf("holiday_monday_days", 0))
    hol_non_monday = int(sf("holiday_non_monday_days", 0))

    def dget(metric, column):
        row = diag.loc[diag["metric"] == metric]
        return row.iloc[0][column] if not row.empty else None

    # ------------------------------------------------------------- comparison.md
    L = []
    L.append("# Comparison of the supervised and autonomous runs")
    L.append("")
    L.append("Produced by `src/comparison/02_write_documents.py` from the tables in `results/comparison/`. "
             "The comparison is read-only: no model was fitted, no observation was removed, and no file from either run was modified.")
    L.append("")
    L.append("## 1. Scope and method")
    L.append("")
    L.append("The two completed runs are compared file-to-file:")
    L.append("")
    L.append("- supervised: `src/workflow/` and `results/workflow/`;")
    L.append("- autonomous: `src/autonomous/` and `results/autonomous/`.")
    L.append("")
    L.append("Coefficient tables are aligned by **term name**, not row order. Differences are computed from the saved full-precision values. "
             "A difference is called rounding only when it is within the coarser file's displayed precision; otherwise it is reported as different. "
             "No leave-one-out calculation, model refit, HAC sensitivity table or new figure was produced.")
    L.append("")
    L.append("## 2. Inputs, sample and exclusions")
    L.append("")
    L.append(table(
        ["Item", "Supervised", "Autonomous", "Match", "Note"],
        [
            (r.metric, r.workflow, r.autonomous, r.match, r.note)
            for r in inputs.itertuples()
        ],
    ))
    L.append("")
    L.append(f"Both runs use {n_rows} rows and {n_cols} columns, remove no row, and fit the same {model_k}-parameter model with {df_resid} residual degrees of freedom. "
             "The supervised run reads the hash-pinned derived file; the autonomous run reads the raw file directly.")
    L.append("")
    L.append("## 3. Weather categories and the crude contrast")
    L.append("")
    rows = []
    for cat in [1, 2, 3, 4]:
        w = weather[(weather["run"] == "workflow") & (weather["weathersit"] == cat)].iloc[0]
        a = weather[(weather["run"] == "autonomous") & (weather["weathersit"] == cat)].iloc[0]
        if cat == 4:
            rows.append(("4", 0, "undefined", "undefined", "undefined", "undefined"))
        else:
            rows.append((cat, int(w["n"]), num(w["mean_cnt"], 4), num(w["sd_cnt"], 4), num(w["median_cnt"], 1), full(w["shared_field_max_abs_diff"])))
    L.append(table(
        ["weathersit", "n", "Mean cnt (both runs)", "SD (both runs)", "Median (both runs)", "Max abs shared-field diff"],
        rows,
    ))
    L.append("")
    L.append(f"Category 4 has no observed days in either run; its mean is undefined, not zero. "
             f"The crude gap (category 3 minus category 1) is {gap_wf!r} rentals/day in both runs; "
             f"the absolute cross-run difference is {gap_diff!r}. The largest absolute difference across n, mean, SD and median is {weather_max!r}.")
    L.append("")
    L.append("Sources: `results/workflow/weather_summary.csv`, `results/workflow/headline.csv`, `results/autonomous/primary_contrast.csv`; "
             "comparison in `weather_categories.csv`.")
    L.append("")
    L.append("## 4. Model specification and the HAC correction")
    L.append("")
    wanted = [
        "estimated_formula",
        "reference_weathersit",
        "covariance",
        "kernel",
        "maxlags",
        "finite_sample_correction_actual",
        "finite_sample_correction_claimed_in_prose",
        "use_t",
        "ci_basis",
    ]
    spec_rows = []
    for item in wanted:
        r = spec[spec["item"] == item].iloc[0]
        spec_rows.append((item, r["workflow"], r["autonomous"], r["match"]))
    L.append(table(["Item", "Supervised", "Autonomous", "Match"], spec_rows))
    L.append("")
    L.append("**Computation versus prose.** The installed statsmodels HAC branch uses `use_correction = kwds.get(\"use_correction\", False)`. "
             "Neither fit call passes `use_correction`, so both runs compute **uncorrected** HAC standard errors. "
             "The supervised prose says so correctly. The autonomous prose says the correction is on in `results/autonomous/model_fit.txt` line 21 "
             "and `results/autonomous/implementation_choices.md` line 67; that is a genuine documentation error with no numerical effect. "
             "The same autonomous file contradicts itself at line 78, which says the correction is off.")
    L.append("")
    L.append("Both runs use `use_t=False` and normal (z) 95% intervals. The full-precision standard errors are identical, so the computation is the same in both runs.")
    L.append("")
    L.append("## 5. Coefficients and uncertainty")
    L.append("")
    L.append(f"All {n_terms} coefficient rows align by term name. All {n_exact} terms match exactly on estimate, HAC SE, statistic, p-value and both confidence limits. "
             f"The largest absolute differences are: estimate {max_est!r}, SE {max_se!r}, statistic {max_stat!r}, p-value {max_p!r}, CI low {max_lo!r}, CI high {max_hi!r}.")
    L.append("")
    key_terms = [
        ("weathersit 2 vs 1", "C(weathersit, Treatment(reference=1))[T.2]"),
        ("weathersit 3 vs 1", "C(weathersit, Treatment(reference=1))[T.3]"),
        ("holiday", "holiday"),
    ]
    key_rows = []
    for label, term in key_terms:
        r = coef[coef["term"] == term].iloc[0]
        key_rows.append((
            label,
            full(r["estimate_wf"]),
            full(r["std_err_wf"]),
            f"[{full(r['ci_low_wf'])}, {full(r['ci_high_wf'])}]",
            full(r["max_abs_field_diff"]),
        ))
    L.append(table(["Term", "Estimate (both runs)", "HAC SE (both runs)", "95% CI (both runs)", "Max abs field diff"], key_rows))
    L.append("")
    L.append("The values above are stored full precision, not the rounded chat summaries. `coefficients_comparison.csv` contains every term and every field, with the workflow value, autonomous value and actual difference side by side.")
    L.append("")
    L.append("## 6. Diagnostics")
    L.append("")
    diag_rows = []
    for r in diag.itertuples():
        diag_rows.append((
            r.metric,
            r.workflow_value,
            r.autonomous_value,
            r.absolute_difference,
            r.status,
        ))
    L.append(table(["Metric", "Workflow", "Autonomous", "Abs diff", "Status"], diag_rows))
    L.append("")
    L.append("Status meanings: `exact` means the saved values are equal; `within_display_precision` means the difference is no larger than the coarser file's display unit; "
             "`not_stored` means one run does not persist that quantity; `different` would mean a difference larger than display rounding. No metric is `different`.")
    L.append("")
    L.append(f"**Residual scale.** The {full(sf('residual_sample_sd'))} / {full(sf('residual_standard_error'))} difference is not a disagreement. The saved values are:")
    L.append("")
    L.append(table(
        ["Quantity", "Value", "Definition"],
        [
            (r.quantity, full(r.value), r.formula_or_definition)
            for r in resid.itertuples()
        ],
    ))
    L.append("")
    L.append(f"The implied SSE values differ by {sci(sf('implied_sse_absolute_difference'))} on a base of about 4.68e8 "
             f"(relative difference {sci(sf('implied_sse_relative_difference'))}), which is stored rounding. "
             f"The observed ratio is {sf('ratio_rse_to_sample_sd')!r}; the expected ratio sqrt({model_n - 1}/{df_resid}) is {sf('expected_ratio_sqrt_730_over_706')!r}.")
    L.append("")
    L.append("## 7. Influence and extreme days")
    L.append("")
    inf_rows = []
    for r in infl.itertuples():
        if r.date in (top_cook_date, top_abs_date):
            inf_rows.append((r.measure, r.run, r.rank, r.date, r.weathersit, r.cnt, r.cooks_d, r.std_resid))
    L.append(table(["Measure", "Run", "Rank", "Date", "weathersit", "cnt", "Cook's D", "Std resid"], inf_rows))
    L.append("")
    L.append(f"The two days are different kinds of extreme. **{top_cook_date}** (category {top_cook_cat}, `cnt` = {top_cook_cnt}) has the largest Cook's D, {full(sf('largest_cooks_d_value'))}. "
             f"**{top_abs_date}** (category {top_abs_cat}, `cnt` = {top_abs_cnt}) has the largest absolute standardized residual, {full(sf('largest_abs_std_resid_value'))}, but a smaller Cook's D, {full(sf('largest_abs_std_resid_cooks_d'))}. "
             "A statement that names the Cook's D day as the largest standardized residual conflates the two rankings; the saved files agree with the distinction above.")
    L.append("")
    L.append("## 8. Interpretations")
    L.append("")
    L.append("Both runs are consistent on the main interpretive limits:")
    L.append("")
    L.append("- estimates are conditional associations, not causal effects;")
    L.append("- HAC is a limited adjustment for autocorrelation and heteroskedasticity, not a repair for a mis-specified mean function;")
    L.append("- category 4 is not estimable because it has no observed days;")
    L.append("- negative fitted values occur and are reported, not clipped;")
    L.append("- no observation was removed, reweighted or re-specified in response to diagnostics.")
    L.append("")
    L.append("The supervised run stores more residual-pattern tables (10 fitted-value bins and quarterly means). "
             "The autonomous run stores an explicit residual-standard-error label, a top-5 absolute-standardized-residual table and a model-refit identity check. "
             "Neither run contains a full written report; both stop at results and interpretation notes.")
    L.append("")
    L.append("## 9. Figures")
    L.append("")
    L.append("Both runs produce weather-means, daily-rentals, residuals-vs-fitted and residuals-vs-date figures. "
             f"The substantive presentation difference is the daily-rentals graph: `src/workflow/04_plot.py` overlays the {cat3} category-3 days as markers, "
             "while `src/autonomous/06_plots.py` plots only the line. The supervised figure can therefore visually support a statement about the category-3 days; "
             "the autonomous figure cannot. This is a presentation difference, not a numerical one.")
    L.append("")
    L.append("## 10. Implementation and instruction differences")
    L.append("")
    L.append("The supervised run was executed in four approved steps (`01_prepare.py` to `04_plot.py`) with choices C-001 to C-019 recorded in `evidence/choices_workflow.md`. "
             "The autonomous run was executed as one eight-script pipeline with a small set of pre-agreed defaults and no access to the supervised scripts, results, logs or choices (except the pinned raw hash). "
             "Both runs resolved `ref=1` as `Treatment(reference=1)`, fitted exactly one model, and used the same HAC settings.")
    L.append("")
    L.append("**Instruction snapshots.** The files `evidence/instructions_before_workflow.md` and `evidence/plan_before_workflow.md` are not pre-workflow snapshots. "
             "`evidence/SNAPSHOT_LIMITATION.md` records that they were created after the supervised workflow and after `plan.md` was last modified, so they cannot establish what was agreed before that run. "
             "The autonomous run's pre-agreed defaults are documented in `results/autonomous/implementation_choices.md`. The six quoted claims are user-supplied chat excerpts, not text stored in either result set; "
             "they are reviewed in `claims_review.md` on that basis.")
    L.append("")
    L.append("**Provider/model record.** The project's only recorded model switch is in the `Project Setup` session, immediately before the first project prompt: `big-pickle` -> `deepseek-v4.1-flash-free`, both provider `opencode`. "
             "It predates both completed runs, so both ran on DeepSeek. The comparison session was interrupted by provider free-limit errors; its per-message model ID did not change. "
             "Exact timestamp and session identifiers: `prompts/model_call_log_comparison.md`.")
    L.append("")
    L.append("## 11. Documentation and provenance findings")
    L.append("")
    issue_rows = [(r.issue_id, r.category, r.file, r.status) for r in issues.itertuples()]
    L.append(table(["ID", "Category", "File", "Status"], issue_rows))
    L.append("")
    L.append("The HAC correction error is the only documentation error that could change a reader's interpretation of the uncertainty. "
             "It does not change any number: both runs store identical uncorrected HAC standard errors. Proposed corrected wording is in `documentation_issues.csv`.")
    L.append("")
    bad = mv[(mv["sha256_match"] != True) | (mv["bytes_match"] != True)]
    bad_expected = str(bad.iloc[0]["sha256_expected"]) if not bad.empty else "not recorded"
    bad_actual = str(bad.iloc[0]["sha256_actual"]) if not bad.empty else "not recorded"
    bad_bytes = bad.iloc[0]["bytes_actual"] if not bad.empty else "not recorded"
    L.append("**Manifest check.** Every file referenced by the workflow manifest, the autonomous artifact manifest, the autonomous run manifest and the pinned input was checked. "
             f"Of {int(sf('manifest_entries_checked', 0))} references, {int(sf('manifest_entries_matching', 0))} match on both SHA-256 and byte size. "
             f"The {int(sf('manifest_entries_mismatching', 0))} mismatches are the same file, `results/autonomous/logs/07_final_verify.log`, referenced twice. "
             f"Its recorded hash is `{bad_expected[:8]}...`; its current hash is `{bad_actual[:8]}...`, at the same {bad_bytes} bytes. "
             "`src/autonomous/07_final_verify.py` hashes logs before `src/autonomous/run_all.py` writes the completed 07 log, so on a re-run the manifest can record the previous run's log. "
             "The saved files are consistent with that mechanism, but the previous log content is not recoverable. This is an unresolved provenance finding, not a numerical disagreement; it was not repaired.")
    L.append("")
    L.append("## 12. Divergence register")
    L.append("")
    L.append(table(
        ["Item", "Classification", "Evidence"],
        [
            ("Input source", "different_by_design", "Derived file vs raw file; both hash-pinned and unchanged."),
            ("Coefficients", "identical", f"{n_exact}/{n_terms} terms exact on all six stored fields."),
            ("HAC SE and 95% CI", "identical", f"{n_exact}/{n_terms} terms exact; same kernel, lags and z basis."),
            ("Weather counts and means", "identical", "n, mean, SD and median match exactly."),
            ("Diagnostics", "identical within stored precision", f"{int(sf('diagnostics_metrics_compared', 0))} metrics: {int(sf('diagnostics_exact', 0))} exact, {int(sf('diagnostics_within_display_precision', 0))} within display precision, {int(sf('diagnostics_not_stored', 0))} not stored, {int(sf('diagnostics_different', 0))} different."),
            ("Residual SD vs residual standard error", "different_denominators, same fit", f"Implied SSE relative difference {sci(sf('implied_sse_relative_difference'))}."),
            ("Largest Cook's D vs largest standardized residual", "different_rankings", f"{top_cook_date} vs {top_abs_date}; both files agree."),
            ("HAC correction prose", "documentation_error", "Autonomous says correction on; computation and its own line 78 say off."),
            ("Daily-rentals figure", "presentation_only", "Supervised overlays category-3 days; autonomous does not."),
            ("07 final-verify log hash", "provenance_mismatch", "Recorded hash does not match current log; cause identified in run order, previous content not saved."),
            ("C-004/C-005 index status", "bookkeeping_inconsistency", "Index says proposed; records say approved."),
            ("Snapshot filenames", "provenance_limitation", "Created after the supervised workflow; not pre-run evidence."),
            ("Execution process", "different_by_design", "Stepwise approvals vs single pipeline with pre-agreed defaults."),
        ],
    ))
    L.append("")
    L.append("## 13. Bottom line")
    L.append("")
    L.append("- The two runs produce numerically identical coefficients, HAC standard errors, confidence intervals and diagnostics to the precision stored.")
    L.append("- The main genuine defect is the autonomous run's prose claim that the finite-sample correction is on; the computation is uncorrected HAC, as in the supervised run.")
    L.append("- The second genuine defect is the stale hash for `logs/07_final_verify.log` in the autonomous artifact inventory.")
    L.append("- The residual-SD vs residual-standard-error difference is a denominator difference, not a disagreement.")
    L.append(f"- The largest Cook's D day ({top_cook_date}) and the largest standardized residual day ({top_abs_date}) are different; any summary that conflates them is wrong.")
    L.append("- No run is a winner. They agree on the estimates and differ in process, documentation and presentation.")
    L.append("")
    L.append("_All numbers above come from the CSV files in this directory; each table names its source file. The comparison itself was produced by `src/comparison/01_compare.py` and `src/comparison/02_write_documents.py`._")
    comparison_md = "\n".join(L) + "\n"
    c.write_text("comparison.md", comparison_md, overwrite)

    # ------------------------------------------------------------- claims_review.md
    C = []
    C.append("# Claim review")
    C.append("")
    C.append("The six claims below were supplied by the user in chat. Their exact wording is **not stored in either run's result files**, so they are treated as user-supplied chat excerpts, not quotations from saved results. "
             "Each is tested against the saved full-precision outputs. Where the saved files do not contain the evidence needed, the claim is recorded as unsupported rather than forced to a verdict.")
    C.append("")
    C.append("## Summary")
    C.append("")
    C.append(table(
        ["Claim", "Verdict", "Reason"],
        [
            ("1. One day drives much of the category-3 result", "Not established", "An influential category-3 day is identified, but no leave-one-out or DFBETA is saved, so 'much' cannot be quantified."),
            ("2. HAC intervals are too narrow", "Not established", "The intervals are uncorrected HAC(7), z-based; no corrected-HAC, OLS or alternative-lag benchmark is saved."),
            ("3. Holiday is weakly identified", "Partly supported, with qualification", f"{hol_days} holiday days, {hol_monday} Mondays, {hol_non_monday} non-Monday; full rank but limited independent variation and an imprecise estimate."),
            (f"4. Residual SD is {full(sf('residual_sample_sd'))} vs {full(sf('residual_standard_error'))}", "Resolved", f"Different denominators for the same SSE: {model_n - 1} vs {df_resid}."),
            ("5. Differing largest-standardized-residual descriptions", "Resolved", f"{top_abs_date} has the largest absolute standardized residual; {top_cook_date} has the largest Cook's D."),
            ("6. Readme supports the Hurricane Sandy statement", "Partly supported, date-dependent", f"Readme cites {top_abs_date} as an example only; it does not document {top_cook_date} or a causal effect."),
        ],
    ))
    C.append("")

    C.append("## Claim 1 - \"One day drives much of the category-3 result\"")
    C.append("")
    C.append("**Verdict: not established as stated.** The saved evidence supports \"one category-3 day is the most influential observation by Cook's D\", not \"drives much of the result\".")
    C.append("")
    C.append("Saved evidence:")
    C.append("")
    C.append(f"- {top_cook_date} is category {top_cook_cat} with `cnt` = {top_cook_cnt}; its Cook's D is {full(sf('largest_cooks_d_value'))}, the largest of the {model_n} days.")
    C.append(f"- The 4/n reference level is {cooks_threshold!r}; {cooks_above} days exceed it. The day is influential, but not unique in being flagged.")
    C.append(f"- Its standardized residual is {full(sf('largest_cooks_d_std_resid'))}. The largest absolute standardized residual belongs to {top_abs_date} (category {top_abs_cat}), {full(sf('largest_abs_std_resid_value'))}.")
    C.append(f"- No leave-one-out coefficient, DFBETA or refit-without-the-day is saved for the category-3 coefficient. The comparison was not allowed to refit, so the size of the day's effect on the adjusted coefficient cannot be measured from the saved files.")
    C.append("")
    C.append(f"What is supported: a single category-3 day is the highest-Cook's-D observation, and the category-3 estimate rests on {cat3} days. "
             "What is not supported: a quantified statement that this day \"drives much\" of the adjusted category-3 result. "
             "A crude arithmetic leave-one-out would describe only the unadjusted mean, not the regression coefficient, and was deliberately not added.")
    C.append("")
    C.append(f"More precise wording: *\"{top_cook_date}, a category-{top_cook_cat} day with {top_cook_cnt} rentals, is the most influential observation by Cook's D. Its influence on the adjusted category-3 coefficient is not quantified in the saved results.\"*")
    C.append("")

    C.append("## Claim 2 - \"HAC intervals are too narrow\"")
    C.append("")
    C.append("**Verdict: not established as a standalone claim.** The saved files describe what was computed; they do not contain a benchmark showing that the intervals are too narrow.")
    C.append("")
    C.append("Saved evidence:")
    C.append("")
    C.append(f"- Both runs use HAC (Newey-West), Bartlett kernel, `maxlags = {maxlags}`, normal (z) 95% intervals.")
    C.append("- The finite-sample correction is **off**. The autonomous prose says it is on; that is a documentation error, not a different computation. Both runs store identical standard errors.")
    C.append("- No corrected-HAC, plain-OLS, t-based or alternative-lag interval is saved. C-008 deliberately excluded a 14-lag check, and this comparison did not add sensitivity tables.")
    C.append(f"- The diagnostics do show strong serial correlation (Durbin-Watson {dget('durbin_watson', 'workflow_value')}; Breusch-Godfrey LM({maxlags}) {dget('breusch_godfrey_lm', 'workflow_value')}, p {dget('breusch_godfrey_lm_p', 'workflow_value')}), which motivates HAC but does not by itself show that the HAC intervals are too narrow.")
    C.append("")
    C.append("What is supported: the intervals are uncorrected HAC(7), z-based, and the model's mean function is misspecified in ways the residual diagnostics describe. "
             "What is not supported: the comparative word \"too narrow\" without a saved alternative. The stronger, evidence-based caveat is model misspecification, not the finite-sample correction.")
    C.append("")
    C.append("More precise wording: *\"The reported intervals are uncorrected HAC(7) intervals with normal critical values. No alternative interval was estimated, so their width relative to corrected HAC, OLS or a different lag window is not established by these results.\"*")
    C.append("")

    C.append("## Claim 3 - \"Holiday is weakly identified\"")
    C.append("")
    C.append("**Verdict: partly supported, but only if \"weakly identified\" means limited independent variation and imprecision.** It is not evidence that the holiday term is unidentified or that there is no association.")
    C.append("")
    C.append("Saved evidence:")
    C.append("")
    C.append(f"- {int(sf('holiday_days', 0))} holiday days in total; {int(sf('holiday_monday_days', 0))} are Mondays and {int(sf('holiday_non_monday_days', 0))} are non-Mondays. No holiday falls on a weekend.")
    C.append(f"- The design matrix is full rank ({design_rank} of {model_k} columns), so the holiday term is not collinear in the exact sense.")
    C.append(f"- The fitted holiday coefficient is {full(sf('holiday_estimate_workflow'))} rentals/day, HAC SE {full(sf('holiday_se_workflow'))}, 95% CI [{full(sf('holiday_ci_low_workflow'))}, {full(sf('holiday_ci_high_workflow'))}].")
    C.append("- The interval excludes zero, so the estimate is not \"no information\"; it is imprecise and its independent variation comes mainly from the six non-Monday holidays once weekday fixed effects are included.")
    C.append("- `plan.md` section 9.5 already flagged this concern before the runs. That pre-specification is not evidence that weak identification has been established; the evidence is the limited variation in the saved data.")
    C.append("")
    C.append("More precise wording: *\"Holiday is estimated from 21 days, 15 of them Mondays. With weekday fixed effects, most independent variation comes from six non-Monday holidays, so the estimate is imprecise and may be confounded with the particular holidays observed.\"*")
    C.append("")

    C.append("## Claim 4 - \"Residual SD is 801 in one run and 814.510 in the other\"")
    C.append("")
    C.append("**Verdict: resolved. The two numbers use different denominators for the same residual sum of squares; they are not a disagreement about the fit.**")
    C.append("")
    C.append("Saved evidence:")
    C.append("")
    C.append(f"- Sample SD of residuals: {full(sf('residual_sample_sd'))} = sqrt(SSE / {model_n - 1}), because n = {model_n} and ddof = 1.")
    C.append(f"- Residual standard error: {full(sf('residual_standard_error'))} = sqrt(SSE / {df_resid}), because df_resid = {df_resid}.")
    C.append(f"- Implied SSE from the sample SD: {full(resid.loc[resid['quantity'] == 'implied_sse_from_sample_sd', 'value'].iloc[0])}.")
    C.append(f"- Implied SSE from the residual standard error: {full(resid.loc[resid['quantity'] == 'implied_sse_from_residual_standard_error', 'value'].iloc[0])}.")
    C.append(f"- Absolute difference: {sci(sf('implied_sse_absolute_difference'))}; relative difference: {sci(sf('implied_sse_relative_difference'))}.")
    C.append(f"- Ratio RSE / sample SD: {sf('ratio_rse_to_sample_sd')!r}; expected sqrt({model_n - 1}/{df_resid}): {sf('expected_ratio_sqrt_730_over_706')!r}.")
    C.append("")
    C.append(f"More precise wording: *\"The sample SD of residuals is {full(sf('residual_sample_sd'))} (ddof = 1, denominator {model_n - 1}). The residual standard error is {full(sf('residual_standard_error'))} (denominator {df_resid}). They describe the same fit.\"*")
    C.append("")

    C.append("## Claim 5 - Differing descriptions of the largest standardized residual")
    C.append("")
    C.append("**Verdict: resolved as a ranking difference, not a numerical disagreement.**")
    C.append("")
    C.append("Saved evidence:")
    C.append("")
    C.append(table(
        ["Day", "weathersit", "cnt", "Cook's D", "Std residual", "Ranking"],
        [
            (top_cook_date, top_cook_cat, top_cook_cnt, full(sf("largest_cooks_d_value")), full(sf("largest_cooks_d_std_resid")), "Largest Cook's D"),
            (top_abs_date, top_abs_cat, top_abs_cnt, full(sf("largest_abs_std_resid_cooks_d")), full(sf("largest_abs_std_resid_value")), "Largest absolute standardized residual"),
        ],
    ))
    C.append("")
    C.append(f"Both saved files agree on these values. If a summary named {top_cook_date} as the largest **standardized residual**, it used the Cook's D ranking for the wrong quantity: {top_cook_date} is the largest **Cook's D**, while {top_abs_date} is the largest **absolute standardized residual**.")
    C.append("")
    C.append(f"More precise wording: *\"{top_cook_date} has the largest Cook's D ({full(sf('largest_cooks_d_value'))}) with a standardized residual of {full(sf('largest_cooks_d_std_resid'))}. {top_abs_date} has the largest absolute standardized residual ({full(sf('largest_abs_std_resid_value'))}) with a Cook's D of {full(sf('largest_abs_std_resid_cooks_d'))}.\"*")
    C.append("")

    C.append("## Claim 6 - \"The Readme supports the Hurricane Sandy statement\"")
    C.append("")
    C.append("**Verdict: partly supported, and only for the specific date and a non-causal reading.**")
    C.append("")
    C.append("Saved evidence:")
    C.append("")
    C.append("- `data/raw/Readme.txt` line 47 says only that a Google query for `\"2012-10-30 washington d.c.\"` returns results related to Hurricane Sandy. It is an example of event detection, not a weather annotation.")
    C.append(f"- The Readme does not mention {top_cook_date}, does not mention 2012-10-31, and does not say that Sandy caused low rentals.")
    C.append(f"- In the data, {top_abs_date} is `weathersit` = {top_abs_cat} with `cnt` = {top_abs_cnt}; {top_cook_date} is `weathersit` = {top_cook_cat} with `cnt` = {top_cook_cnt}.")
    C.append("")
    C.append(f"What is supported: a statement that the Readme gives **2012-10-30** as an example of an event traceable to Hurricane Sandy. "
             f"What is not supported: linking the **{top_cook_date}** category-3 minimum to Sandy, or making any causal claim about Sandy's effect on rentals. "
             "Any broader attribution is external inference, not evidence from the Readme or either run.")
    C.append("")
    C.append(f"More precise wording: *\"The Readme uses 2012-10-30 as an example of an event that a search links to Hurricane Sandy. It does not document {top_cook_date}, the category-3 minimum, or a causal effect.\"*")
    C.append("")
    C.append("---")
    C.append("")
    C.append("_Sources: `results/comparison/influence_comparison.csv`, `coefficients_comparison.csv`, `weather_categories.csv`, `residual_scale_reconciliation.csv`, `diagnostics_comparison.csv`, `documentation_issues.csv`; raw-data values are as stored in `results/autonomous/influence_top.csv`. "
             "The Readme is quoted from `data/raw/Readme.txt` and was not modified._")
    claims_md = "\n".join(C) + "\n"
    c.write_text("claims_review.md", claims_md, overwrite)

    # --------------------------------------------------------- verification_ledger.md
    V = []
    V.append("# Verification ledger")
    V.append("")
    V.append("This ledger separates **agent-performed checks** from **Karlo's manual verification**. They are not interchangeable. "
             "Checks 1-10 in `verification.md` include document review and visual inspection; they are not all independent Excel recalculations, and only Check 7 recomputes the headline from raw data.")
    V.append("")
    V.append("## Agent-performed checks")
    V.append("")
    V.append(table(
        ["Check", "What was checked", "Saved evidence"],
        [
            ("Supervised prepare", f"{int(sf('workflow_prepare_validations', 0))} validation rows: hash, size, schema, dates, counts, sort, re-read identity", "results/workflow/prepare_log.md"),
            ("Supervised describe/model/plot", "PASS/FAIL checks embedded in 02_describe.py, 03_model.py and 04_plot.py; their console logs were not persisted as separate files", "src/workflow/02_describe.py, 03_model.py, 04_plot.py; results/workflow/*.csv"),
            ("Supervised manifest", f"{int(sf('workflow_manifest_entries', 0))} entries; all matched current files in this comparison", "results/workflow/manifest.csv; results/comparison/manifest_verification.csv"),
            ("Autonomous design", f"{int(sf('autonomous_design_checks', 0))} checks: schema, dtypes, ranges, dates, identity checks", "results/autonomous/checks.csv"),
            ("Autonomous contrast", f"{int(sf('autonomous_contrast_checks', 0))} checks: rows read/used/dropped, cnt identity, negative counts", "results/autonomous/checks_contrast.csv"),
            ("Autonomous self-check", "Stdlib-only recomputation of the crude contrast; largest absolute difference 0.000e+00", "results/autonomous/self_check.md"),
            ("Autonomous hash gate", "Raw SHA-256 and size match the pinned record at start", "results/autonomous/input_manifest.md"),
            ("Autonomous final verify", f"Raw hash rechecked at end; {int(sf('autonomous_artifact_entries', 0))}-file artifact inventory written", "results/autonomous/final_verification.md; artifacts_manifest.csv"),
            ("Comparison coefficient check", f"{n_terms} terms aligned by name; {n_exact} exact on all six fields", "results/comparison/coefficients_comparison.csv"),
            ("Comparison diagnostics check", f"{int(sf('diagnostics_metrics_compared', 0))} metrics compared; {int(sf('diagnostics_different', 0))} classified different", "results/comparison/diagnostics_comparison.csv"),
            ("Comparison manifest check", f"{int(sf('manifest_entries_checked', 0))} references checked; {int(sf('manifest_entries_matching', 0))} match; {int(sf('manifest_entries_mismatching', 0))} mismatches (same log, referenced twice)", "results/comparison/manifest_verification.csv"),
            ("Comparison read-only check", "SHA-256 before and after for raw, derived, both manifests and key result files", "results/comparison/hashes_before_after.csv"),
        ],
    ))
    V.append("")
    V.append("The comparison's own checks are **agent-performed**. They do not become independent user verification because they are saved in `results/comparison/`.")
    V.append("")
    V.append("## Karlo's manual verification (`verification.md`)")
    V.append("")
    V.append(table(
        ["Check", "Type of review", "What it does and does not establish"],
        [
            ("1. Dataset size", "Manual Excel row count", "Confirms 731 data rows and 16 columns; does not verify values."),
            ("2. Date range", "Manual Excel inspection", "Confirms 2011-01-01 to 2012-12-31."),
            ("3. Rental totals", "Manual Excel addition, first five rows", "Confirms cnt = casual + registered for five rows, not all 731."),
            ("4. Summary-table consistency", "Manual calculator", "Confirms category counts sum to 731 and the headline label direction; explicitly did not recalculate means."),
            ("5. Specification/report consistency", "Document comparison", "Confirms formula, n, reference, HAC lags and reported weather estimates against saved outputs; did not independently recompute the regression."),
            ("6. Figure presentation", "Visual inspection", "Confirms labels, units, rounded means and the category-3 legend in the supervised daily-rentals figure; does not verify every point."),
            ("7. Independent headline", "Manual Excel COUNTIF/AVERAGEIF", "Independently recomputes counts, means and the crude gap from raw data; matches to displayed precision, not full stored precision. Does not verify the regression."),
            ("8. Error-log completeness", "Document review", "Confirms entries are present in mistakes.md; does not verify every historical issue."),
            ("9. Restoration review", "Review of agent report", "Reviews the agent's hash and restoration evidence; Karlo did not independently compute the hashes."),
            ("10. Autonomous output review", "Manual reading and visual inspection", "Confirms settings visually and reviews the agent's hash claim; did not independently recompute the hash. Notes that the autonomous daily-rentals graph lacks category-3 markers."),
        ],
    ))
    V.append("")
    V.append("Check 7 is the only check that independently recalculates a reported number from raw data. Checks 1-4 and 7 are Excel-based; Checks 5, 8 and 9 are document reviews; Checks 6 and 10 are visual reviews. "
             "None of Checks 1-10 independently recomputes the adjusted regression coefficients or the HAC standard errors.")
    V.append("")
    V.append("## What this comparison adds")
    V.append("")
    V.append("- It verifies the **full stored precision** of the coefficient tables, not just displayed values.")
    V.append("- It checks every file referenced by both manifests, not only the manifest files.")
    V.append("- It records the one manifest hash mismatch and the one substantive documentation error without repairing either run.")
    V.append("- It keeps the claim review separate from Karlo's manual checks.")
    verification_md = "\n".join(V) + "\n"
    c.write_text("verification_ledger.md", verification_md, overwrite)

    # ------------------------------------------------------------------- README.md
    R = []
    R.append("# Comparison outputs")
    R.append("")
    R.append("Read-only comparison of the supervised run (`src/workflow/`, `results/workflow/`) and the autonomous run (`src/autonomous/`, `results/autonomous/`). "
             "Produced by `src/comparison/01_compare.py` and `src/comparison/02_write_documents.py`.")
    R.append("")
    R.append("**Start here:** `comparison.md` for the summary, `claims_review.md` for the six user-supplied claims, and `comparison_summary.csv` for headline numbers.")
    R.append("")
    R.append("## Files")
    R.append("")
    R.append(table(
        ["File", "Contents"],
        [
            ("comparison.md", "Main narrative: inputs, sample, specification, coefficients, diagnostics, influence, interpretations, figures and divergence register."),
            ("comparison_summary.csv", "Headline cross-run scalars, each pointing to the table that produced it."),
            ("inputs_and_sample.csv", "Input paths and hashes, rows read/used/dropped, columns, dates, model dimensions and crude gap."),
            ("model_specification.csv", "Formula, references, HAC settings, actual vs claimed correction, inference basis and software versions."),
            ("weather_categories.csv", "Category counts, shares, means, SDs, medians, extrema and cross-run differences."),
            ("coefficients_comparison.csv", f"All {n_terms} terms, aligned by name, with workflow value, autonomous value and actual difference for every field."),
            ("diagnostics_comparison.csv", f"{int(sf('diagnostics_metrics_compared', 0))} diagnostics with values, absolute difference, tolerance and status."),
            ("residual_scale_reconciliation.csv", f"Why {full(sf('residual_sample_sd'))} and {full(sf('residual_standard_error'))} are the same fit with different denominators."),
            ("influence_comparison.csv", "Top-5 Cook's D and top-5 absolute standardized residual rows from both runs."),
            ("documentation_issues.csv", "Genuine documentation errors and provenance findings, with proposed corrected wording."),
            ("manifest_verification.csv", "Every file referenced by both manifests, the run manifest and the pinned input, with expected/actual hashes."),
            ("hashes_before_after.csv", "Proof that the raw data, derived data, manifests and key result files were unchanged during the comparison."),
            ("claims_review.md", "The six claims, each with verdict, saved evidence, limits and more precise wording."),
            ("verification_ledger.md", "Separates agent-performed checks from Karlo's manual verification, Checks 1-10."),
            ("run_log.md", "Commands, timestamps, environment, assertions and the no-refit/no-removal statement."),
            ("run_environment.csv", "Machine-readable environment and run metadata."),
            ("manifest.csv", "Inventory and hashes of the comparison outputs themselves."),
        ],
    ))
    R.append("")
    R.append("## Key findings")
    R.append("")
    R.append(f"- All {n_terms} coefficient terms match exactly on estimate, HAC SE, statistic, p-value and both confidence limits.")
    R.append("- The crude gap and category summaries match exactly.")
    R.append("- The autonomous run's prose incorrectly says the finite-sample correction is on; the computation is uncorrected HAC, as in the supervised run.")
    R.append("- The autonomous artifact inventory has one stale hash, for `logs/07_final_verify.log`; the cause is in the run order, and the previous content is not recoverable.")
    R.append(f"- The {sf('residual_sample_sd')!r} vs {sf('residual_standard_error')!r} residual-scale difference is a denominator difference ({model_n - 1} vs {df_resid}), not a disagreement.")
    R.append(f"- The largest Cook's D day ({top_cook_date}) and the largest absolute standardized residual day ({top_abs_date}) are different.")
    R.append("")
    R.append("## Non-goals")
    R.append("")
    R.append("No model was fitted or refitted; no leave-one-out, DFBETA, HAC sensitivity table or new figure was produced; no observation was removed or reweighted; no file from either run was modified. "
             "The earlier runs and their logs are preserved unchanged.")
    R.append("")
    R.append("## Reproduce")
    R.append("")
    R.append("```powershell")
    R.append("uv run python src/comparison/01_compare.py --overwrite")
    R.append("uv run python src/comparison/02_write_documents.py --overwrite")
    R.append("```")
    R.append("")
    R.append("The comparison is deterministic given the saved inputs. The `--overwrite` flag is needed only to regenerate comparison outputs; it never touches either original run.")
    readme_md = "\n".join(R) + "\n"
    c.write_text("README.md", readme_md, overwrite)

    # ------------------------------------------------------------------- run_log.md
    env_map = dict(zip(env["component"], env["version"]))
    G = []
    G.append("# Comparison run log")
    G.append("")
    G.append(f"- First script started (UTC): `{env_map.get('first_script_started_utc', 'not recorded')}`")
    G.append(f"- First script finished (UTC): `{env_map.get('first_script_finished_utc', 'not recorded')}`")
    G.append(f"- Second script started (UTC): `{SECOND_STARTED}`")
    G.append(f"- Second script finished (UTC): `{c.utcnow()}`")
    G.append(f"- Working directory: `{env_map.get('cwd', 'not recorded')}`")
    G.append("- The comparison began on 2026-12-03 and was interrupted by the provider free-usage limit; the script timestamps above are the final rerun on 2026-12-04.")
    G.append("")
    G.append("## Commands")
    G.append("")
    G.append("```powershell")
    G.append("uv run python src/comparison/01_compare.py --overwrite")
    G.append("uv run python src/comparison/02_write_documents.py --overwrite")
    G.append("```")
    G.append("")
    G.append("## Environment")
    G.append("")
    G.append(table(
        ["Component", "Version"],
        [(r.component, r.version) for r in env.itertuples() if r.component not in ("command",)],
    ))
    G.append("")
    G.append("## Inputs and assertions")
    G.append("")
    raw_sha = inputs.loc[inputs["metric"] == "input_sha256", "autonomous"].iloc[0]
    G.append(f"- Raw input SHA-256: `{raw_sha}`")
    G.append("- The raw and derived inputs were hashed before and after the comparison; all tracked hashes match (`hashes_before_after.csv`).")
    G.append(f"- {n_terms} coefficient terms were aligned by name; {n_exact} matched exactly on all six stored fields.")
    G.append(f"- {int(sf('manifest_entries_checked', 0))} manifest references were checked; {int(sf('manifest_entries_mismatching', 0))} mismatched, both the same `logs/07_final_verify.log` file.")
    G.append(f"- {int(sf('diagnostics_metrics_compared', 0))} diagnostics were compared; {int(sf('diagnostics_different', 0))} were classified different.")
    G.append("")
    G.append("## Session continuity and model metadata")
    G.append("")
    G.append("- Comparison session: `Comparison & Review` (`ses_dc35990bbffenyjxSHiT7uaptN`).")
    G.append("- Available model identifiers: **DeepSeek V4.1 Flash Free**, provider `opencode`, model ID `deepseek-v4.1-flash-free`, variant `default`. No build or version string is exposed; none is asserted.")
    G.append("- The project's only recorded model switch is in the `Project Setup` session (`ses_dc807af1affecR3SEGOB5t2A4E`) at 2026-12-02T18:17:13.731Z: `big-pickle` -> `deepseek-v4.1-flash-free`, both provider `opencode`, immediately before the first project prompt. It predates both completed runs, so it is not a difference between them.")
    G.append("- The comparison was interrupted by `provider.free-limit` errors at 2026-12-03T16:34:51Z, 2026-12-03T16:45:56Z and 2026-12-03T20:45:03Z. The resumed work records the same model ID; no different model ID is asserted.")
    G.append("- Details: `prompts/model_call_log_comparison.md`; prompts: `prompts/comparison_prompts.md`; responses: `prompts/comparison_responses.md`.")
    G.append("")
    G.append("## Explicit scope statements")
    G.append("")
    G.append("- No model was fitted or refitted.")
    G.append("- No observation was removed, trimmed, imputed or reweighted.")
    G.append("- No predictor, reference category, lag window or covariance setting was changed.")
    G.append("- No file in `results/workflow/`, `results/autonomous/`, `data/raw/` or `data/derived/` was modified.")
    G.append("- The one manifest mismatch was recorded, not repaired.")
    G.append("- The six claims are user-supplied chat excerpts, not saved result text.")
    G.append("")
    G.append("The comparison scripts read saved files only and write only under `results/comparison/`. The choice log (`evidence/choices_comparison.md`) and the comparison session logs (`prompts/`) are separate records written outside that directory.")
    run_log_md = "\n".join(G) + "\n"
    c.write_text("run_log.md", run_log_md, overwrite)

    # -------------------------------------------------------------------- manifest
    produced = {
        "inputs_and_sample.csv": "src/comparison/01_compare.py",
        "model_specification.csv": "src/comparison/01_compare.py",
        "weather_categories.csv": "src/comparison/01_compare.py",
        "coefficients_comparison.csv": "src/comparison/01_compare.py",
        "diagnostics_comparison.csv": "src/comparison/01_compare.py",
        "residual_scale_reconciliation.csv": "src/comparison/01_compare.py",
        "influence_comparison.csv": "src/comparison/01_compare.py",
        "documentation_issues.csv": "src/comparison/01_compare.py",
        "manifest_verification.csv": "src/comparison/01_compare.py",
        "comparison_summary.csv": "src/comparison/01_compare.py",
        "hashes_before_after.csv": "src/comparison/01_compare.py",
        "run_environment.csv": "src/comparison/01_compare.py",
        "comparison.md": "src/comparison/02_write_documents.py",
        "claims_review.md": "src/comparison/02_write_documents.py",
        "verification_ledger.md": "src/comparison/02_write_documents.py",
        "README.md": "src/comparison/02_write_documents.py",
        "run_log.md": "src/comparison/02_write_documents.py",
    }
    rows = []
    for p in sorted(c.OUT.iterdir()):
        if not p.is_file() or p.name == "manifest.csv":
            continue
        rel = p.name
        if rel not in produced:
            continue
        if p.suffix == ".csv":
            kind = "table"
            try:
                nrows = len(pd.read_csv(p))
            except Exception:
                nrows = None
        else:
            kind = "document"
            nrows = None
        rows.append({
            "output_path": f"results/comparison/{rel}",
            "produced_by": produced[rel],
            "kind": kind,
            "rows": nrows,
            "bytes": p.stat().st_size,
            "sha256": c.sha256_of(p),
            "created_utc": datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "note": "",
        })
    man = pd.DataFrame(rows)
    c.write_df(man, "manifest.csv", overwrite)

    print(f"Documents written: comparison.md, claims_review.md, verification_ledger.md, README.md, run_log.md")
    print(f"Manifest entries: {len(man)}")


if __name__ == "__main__":
    main()
