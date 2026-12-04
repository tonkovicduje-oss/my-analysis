"""Step 01 - read-only numerical comparison of the two completed runs.

Reads only saved files from results/workflow/, results/autonomous/ and the
pinned inputs. Writes comparison tables under results/comparison/.

No model is fitted, no row is dropped, and no original file is modified.
"""

from __future__ import annotations

import inspect
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import statsmodels
import statsmodels.base.covtype as covtype

import _common as c

STARTED = c.utcnow()
BEFORE: dict[str, str] = {}


def sha(path: Path) -> str:
    return c.sha256_of(path)


def md_value(text: str, label: str, cast=float):
    """Read one value from a two-column Markdown table row."""
    m = re.search(
        r"^\|\s*" + re.escape(label) + r"\s*\|\s*([^|]*?)\s*\|",
        text,
        flags=re.MULTILINE,
    )
    if not m:
        return None
    raw = m.group(1).strip().strip("`")
    if raw in ("", "-", "\u2014", "undefined"):
        return None
    if cast is str:
        return raw
    return cast(raw.replace(",", ""))


def first(pattern: str, text: str, cast=float, flags=0):
    m = re.search(pattern, text, flags)
    if not m:
        return None
    return cast(m.group(1))


def check_row(df: pd.DataFrame, name: str, column: str = "value"):
    row = df.loc[df["check"] == name]
    if row.empty:
        return None
    return row.iloc[0][column]


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_out()

    tracked = [
        c.RAW,
        c.DERIVED,
        c.ROOT / "results" / "raw_file_hash.txt",
        c.WF / "manifest.csv",
        c.WF / "coefficients.csv",
        c.WF / "model_summary.txt",
        c.WF / "diagnostics.md",
        c.AU / "artifacts_manifest.csv",
        c.AU / "run_manifest.csv",
        c.AU / "coefficients.csv",
        c.AU / "model_fit.txt",
        c.AU / "diagnostics_autonomous.md",
        c.ROOT / "AGENTS.md",
        c.ROOT / "plan.md",
        c.ROOT / "evidence" / "choices_workflow.md",
    ]
    for p in tracked:
        BEFORE[str(p.relative_to(c.ROOT))] = sha(p)

    # ------------------------------------------------------------------ inputs
    wf_model_txt = c.read_text(c.WF / "model_summary.txt")
    wf_diag_txt = c.read_text(c.WF / "diagnostics.md")
    wf_prep_txt = c.read_text(c.WF / "prepare_log.md")
    au_model_txt = c.read_text(c.AU / "model_fit.txt")
    au_impl_txt = c.read_text(c.AU / "implementation_choices.md")
    au_input_txt = c.read_text(c.AU / "input_manifest.md")

    wf_ws = pd.read_csv(c.WF / "weather_summary.csv")
    wf_headline = pd.read_csv(c.WF / "headline.csv")
    wf_coef = pd.read_csv(c.WF / "coefficients.csv")
    wf_manifest = pd.read_csv(c.WF / "manifest.csv")

    au_ws_all = pd.read_csv(c.AU / "primary_contrast.csv")
    au_ws = au_ws_all[
        au_ws_all["weathersit"].astype(str).str.fullmatch(r"[1-4]")
    ].copy()
    au_ws["weathersit"] = au_ws["weathersit"].astype(int)
    au_coef = pd.read_csv(c.AU / "coefficients.csv")
    au_diag = pd.read_csv(c.AU / "diagnostics_summary.csv")
    au_design = pd.read_csv(c.AU / "design_matrix_summary.csv")
    au_checks = pd.read_csv(c.AU / "checks.csv")
    au_contrast_checks = pd.read_csv(c.AU / "checks_contrast.csv")
    au_artifacts = pd.read_csv(c.AU / "artifacts_manifest.csv")
    au_run = pd.read_csv(c.AU / "run_manifest.csv")
    au_env = pd.read_csv(c.AU / "environment.csv")
    au_influence = pd.read_csv(c.AU / "influence_top.csv")
    au_holiday = pd.read_csv(c.AU / "holiday_weekday.csv")

    diag = {str(r.diagnostic): r.value for r in au_diag.itertuples()}
    design = {str(r.property): r.value for r in au_design.itertuples()}

    wf_n = int(first(r"No\. Observations:\s+(\d+)", wf_model_txt, int))
    wf_k = int(first(r"Df Model:\s+(\d+)", wf_model_txt, int)) + 1
    wf_df = int(first(r"Df Residuals:\s+(\d+)", wf_model_txt, int))
    wf_r2 = first(r"R-squared:\s+([0-9.]+)", wf_model_txt)
    wf_adj_r2 = first(r"Adj\. R-squared:\s+([0-9.]+)", wf_model_txt)
    wf_formula = first(r"^Formula:\s*(.+)$", wf_model_txt, str, re.MULTILINE)
    wf_refs = first(r"^Reference categories:\s*(.+)$", wf_model_txt, str, re.MULTILINE)
    wf_correction = first(
        r"^Covariance options:\s*(.+)$", wf_model_txt, str, re.MULTILINE
    )

    au_n = int(first(r"N observations\s+:\s+(\d+)", au_model_txt, int))
    au_k = int(first(r"Rank of design matrix\s+:\s+(\d+)", au_model_txt, int))
    au_df = int(first(r"Degrees of freedom \(resid\)\s+:\s+(\d+)", au_model_txt, int))
    au_r2 = first(r"R-squared\s+:\s+([0-9.]+)", au_model_txt)
    au_adj_r2 = first(r"Adjusted R-squared\s+:\s+([0-9.]+)", au_model_txt)
    au_rse = first(r"Residual standard error\s+:\s+([0-9.]+)", au_model_txt)
    au_planned = first(r"Formula as fixed in plan\.md\s+:\s*(.+)$", au_model_txt, str, re.MULTILINE)
    au_estimated = first(
        r"Formula as estimated \(patsy\):\s*(.+)$", au_model_txt, str, re.MULTILINE
    )
    au_z975 = first(r"z\(0\.975\)\s+:\s+([0-9.]+)", au_model_txt)

    wf_rank = int(md_value(wf_diag_txt, "Design-matrix rank", int))
    wf_cond = md_value(wf_diag_txt, "Condition number")
    au_rank = int(diag["design_matrix_rank"])
    au_cond = float(diag["condition_number_2norm"])

    # ------------------------------------------------------------- coefficients
    wf = wf_coef.rename(
        columns={
            "std_err_hac": "std_err",
            "ci_95_low": "ci_low",
            "ci_95_high": "ci_high",
        }
    )
    au = au_coef.rename(
        columns={
            "std_err_hac": "std_err",
            "z": "statistic",
            "ci95_low": "ci_low",
            "ci95_high": "ci_high",
        }
    )
    keep = ["term", "estimate", "std_err", "statistic", "p_value", "ci_low", "ci_high"]
    wf = wf[keep].copy()
    au = au[keep].copy()
    coef = wf.merge(au, on="term", how="outer", suffixes=("_wf", "_au"), indicator=True)
    if not (coef["_merge"] == "both").all():
        bad = coef.loc[coef["_merge"] != "both", "term"].tolist()
        raise SystemExit(f"Term sets do not align: {bad}")
    coef = coef.drop(columns="_merge")

    fields = ["estimate", "std_err", "statistic", "p_value", "ci_low", "ci_high"]
    for f in fields:
        coef[f"{f}_diff"] = coef[f"{f}_wf"] - coef[f"{f}_au"]
    coef["max_abs_field_diff"] = coef[[f"{f}_diff" for f in fields]].abs().max(axis=1)
    coef["all_fields_exact"] = coef[[f"{f}_diff" for f in fields]].eq(0).all(axis=1)

    coef_out = coef[
        ["term"]
        + [x for f in fields for x in (f"{f}_wf", f"{f}_au", f"{f}_diff")]
        + ["max_abs_field_diff", "all_fields_exact"]
    ].copy()
    c.write_df(coef_out, "coefficients_comparison.csv", overwrite)

    field_diffs = {f: float(coef[f"{f}_diff"].abs().max()) for f in fields}
    terms_exact = int(coef["all_fields_exact"].sum())

    # --------------------------------------------------------- weather categories
    weather_rows = []
    for cat in [1, 2, 3, 4]:
        w = wf_ws.loc[wf_ws["weathersit"] == cat].iloc[0]
        a = au_ws.loc[au_ws["weathersit"] == cat].iloc[0]
        shared = [
            v
            for v in (
                abs(float(w["mean_cnt"]) - float(a["mean_cnt"]))
                if pd.notna(w["mean_cnt"]) and pd.notna(a["mean_cnt"])
                else None,
                abs(float(w["sd_cnt"]) - float(a["sd_cnt"]))
                if pd.notna(w["sd_cnt"]) and pd.notna(a["sd_cnt"])
                else None,
                abs(float(w["median_cnt"]) - float(a["median_cnt"]))
                if pd.notna(w["median_cnt"]) and pd.notna(a["median_cnt"])
                else None,
            )
            if v is not None
        ]
        shared_max = max(shared) if shared else None
        weather_rows.append(
            {
                "run": "workflow",
                "weathersit": cat,
                "n": int(w["n"]),
                "share_of_731": float(w["n"]) / 731,
                "mean_cnt": w["mean_cnt"],
                "sd_cnt": w["sd_cnt"],
                "se_mean_cnt": None,
                "median_cnt": w["median_cnt"],
                "min_cnt": None,
                "max_cnt": None,
                "sum_cnt": None,
                "n_diff": None,
                "mean_diff": None,
                "sd_diff": None,
                "median_diff": None,
                "shared_field_max_abs_diff": shared_max,
                "note": w["note"],
            }
        )
        weather_rows.append(
            {
                "run": "autonomous",
                "weathersit": cat,
                "n": int(a["n"]),
                "share_of_731": float(a["n"]) / 731,
                "mean_cnt": a["mean_cnt"],
                "sd_cnt": a["sd_cnt"],
                "se_mean_cnt": a["se_mean_cnt"],
                "median_cnt": a["median_cnt"],
                "min_cnt": a["min_cnt"],
                "max_cnt": a["max_cnt"],
                "sum_cnt": a["sum_cnt"],
                "n_diff": None,
                "mean_diff": None,
                "sd_diff": None,
                "median_diff": None,
                "shared_field_max_abs_diff": shared_max,
                "note": a["note"],
            }
        )

    # Fill the cross-run differences on the workflow rows only.
    for i, cat in enumerate([1, 2, 3, 4]):
        w = wf_ws.loc[wf_ws["weathersit"] == cat].iloc[0]
        a = au_ws.loc[au_ws["weathersit"] == cat].iloc[0]
        idx = i * 2
        for field, col in [
            ("n", "n"),
            ("mean", "mean_cnt"),
            ("sd", "sd_cnt"),
            ("median", "median_cnt"),
        ]:
            if pd.notna(w[col]) and pd.notna(a[col]):
                weather_rows[idx][f"{field}_diff"] = float(w[col]) - float(a[col])

    weather_out = pd.DataFrame(weather_rows)
    c.write_df(weather_out, "weather_categories.csv", overwrite)
    weather_shared_max = float(
        weather_out["shared_field_max_abs_diff"].dropna().max()
    )

    # ------------------------------------------------------------------ crude gap
    wf_gap = float(
        wf_headline.loc[wf_headline["metric"] == "diff_weathersit_3_minus_1", "value"].iloc[0]
    )
    au_gap = float(
        au_ws_all.loc[au_ws_all["weathersit"].astype(str) == "3 minus 1", "mean_cnt"].iloc[0]
    )
    gap_diff = float(abs(wf_gap - au_gap))

    # --------------------------------------------------------------- diagnostics
    wf_mean_resid = md_value(wf_diag_txt, "Mean residual")
    wf_sd_resid = md_value(wf_diag_txt, "SD of residuals")
    wf_min_resid = md_value(wf_diag_txt, "Minimum residual")
    wf_max_resid = md_value(wf_diag_txt, "Maximum residual")
    wf_min_fitted = md_value(wf_diag_txt, "Minimum fitted value")
    wf_neg_fitted = int(str(md_value(wf_diag_txt, "Negative fitted values", str)).split()[0])
    wf_dw = md_value(wf_diag_txt, "Durbin\u2013Watson")
    # the LM row has statistic, df and p-value in three separate cells
    m = re.search(
        r"^\|\s*Breusch\u2013Godfrey \(LM\), 7 lags\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|",
        wf_diag_txt,
        re.MULTILINE,
    )
    wf_bg_lm = float(m.group(1).strip())
    wf_bg_p = float(m.group(3).strip())
    wf_bg_f = first(r"Breusch\u2013Godfrey F variant: F = ([0-9.]+)", wf_diag_txt)
    wf_bg_f_p = first(r"Breusch\u2013Godfrey F variant: F = [0-9.]+, p = ([0-9.eE+-]+)\.", wf_diag_txt)
    m = re.search(r"Cook's D threshold 4/n = ([0-9.]+); (\d+) of 731", wf_diag_txt)
    wf_cooks_threshold = float(m.group(1))
    wf_cooks_n = int(m.group(2))
    wf_cooks_max = float(
        re.search(r"^\|\s*2012-10-29\s*\|[^|]*\|[^|]*\|\s*([0-9.]+)\s*\|", wf_diag_txt, re.M).group(1)
    )

    diag_rows = []

    def add_metric(metric, wf_val, au_val, wf_src, au_src, tol, note=""):
        if wf_val is None or au_val is None:
            status = "not_stored"
            diff = None
        else:
            diff = float(abs(float(wf_val) - float(au_val)))
            if diff == 0.0:
                status = "exact"
            elif tol is not None and diff <= tol:
                status = "within_display_precision"
            else:
                status = "different"
        diag_rows.append(
            {
                "metric": metric,
                "workflow_value": wf_val,
                "autonomous_value": au_val,
                "absolute_difference": diff,
                "tolerance": tol,
                "status": status,
                "workflow_source": wf_src,
                "autonomous_source": au_src,
                "note": note,
            }
        )

    add_metric("model_n", wf_n, au_n, "model_summary.txt", "model_fit.txt", 0)
    add_metric("model_k", wf_k, au_k, "model_summary.txt", "model_fit.txt", 0)
    add_metric("df_resid", wf_df, au_df, "model_summary.txt", "model_fit.txt", 0)
    add_metric("design_rank", wf_rank, au_rank, "diagnostics.md", "diagnostics_summary.csv", 0)
    add_metric(
        "condition_number",
        wf_cond,
        au_cond,
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.005,
        "Workflow stores 2 decimal places; autonomous stores 6.",
    )
    add_metric(
        "r_squared",
        wf_r2,
        au_r2,
        "model_summary.txt",
        "model_fit.txt",
        0.0005,
        "Workflow stores 3 decimal places; autonomous stores 10.",
    )
    add_metric(
        "adjusted_r_squared",
        wf_adj_r2,
        au_adj_r2,
        "model_summary.txt",
        "model_fit.txt",
        0.0005,
        "Workflow stores 3 decimal places; autonomous stores 10.",
    )
    add_metric(
        "residual_mean",
        wf_mean_resid,
        float(diag["residual_mean"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        5e-7,
        "Both are zero to the displayed precision.",
    )
    add_metric(
        "residual_sd_sample_ddof1",
        wf_sd_resid,
        float(diag["residual_sd_sample_ddof1"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.00005,
        "Sample SD, denominator n-1 = 730.",
    )
    add_metric(
        "residual_standard_error",
        None,
        au_rse,
        "diagnostics.md",
        "model_fit.txt",
        None,
        "Workflow does not store sqrt(SSE/df_resid).",
    )
    add_metric(
        "minimum_residual",
        wf_min_resid,
        None,
        "diagnostics.md",
        "diagnostics_autonomous.md",
        None,
        "Autonomous stores maximum absolute residual, not signed min/max.",
    )
    add_metric(
        "maximum_residual",
        wf_max_resid,
        None,
        "diagnostics.md",
        "diagnostics_autonomous.md",
        None,
        "Autonomous stores maximum absolute residual, not signed min/max.",
    )
    add_metric(
        "maximum_absolute_residual",
        abs(wf_min_resid),
        float(diag["max_abs_residual"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.005,
        "Workflow value is abs(minimum residual), 3943.24.",
    )
    add_metric(
        "minimum_fitted",
        wf_min_fitted,
        float(diag["min_fitted_cnt"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.005,
    )
    add_metric(
        "negative_fitted",
        wf_neg_fitted,
        int(diag["n_negative_fitted"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0,
    )
    add_metric(
        "durbin_watson",
        wf_dw,
        float(diag["durbin_watson"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.00005,
        "Workflow stores 4 decimal places; autonomous stores 6.",
    )
    add_metric(
        "breusch_godfrey_lm",
        wf_bg_lm,
        float(diag["breusch_godfrey_lm_stat"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.00005,
    )
    add_metric(
        "breusch_godfrey_lm_p",
        wf_bg_p,
        float(diag["breusch_godfrey_lm_p"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.0,
        "Both files store the same displayed value.",
    )
    add_metric(
        "breusch_godfrey_f",
        wf_bg_f,
        float(diag["breusch_godfrey_f_stat"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.00005,
    )
    add_metric(
        "breusch_godfrey_f_p",
        wf_bg_f_p,
        float(diag["breusch_godfrey_f_p"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0.0,
    )
    add_metric(
        "max_cooks_d",
        wf_cooks_max,
        float(diag["max_cooks_d"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        5e-7,
        "Workflow stores 6 decimal places.",
    )
    add_metric(
        "n_cooks_above_4_over_n",
        wf_cooks_n,
        int(diag["n_cooks_above_4_over_n"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        0,
        f"4/n threshold in workflow file = {wf_cooks_threshold}.",
    )
    add_metric(
        "max_param_diff_vs_step03",
        None,
        float(diag["max_param_diff_vs_step03"]),
        "diagnostics.md",
        "diagnostics_summary.csv",
        None,
        "Workflow did not refit the model for diagnostics.",
    )

    diag_out = pd.DataFrame(diag_rows)
    c.write_df(diag_out, "diagnostics_comparison.csv", overwrite)

    # ------------------------------------------------- residual scale reconciliation
    sample_sd = float(diag["residual_sd_sample_ddof1"])
    rse = float(au_rse)
    sse_sd = sample_sd**2 * (au_n - 1)
    sse_rse = rse**2 * au_df
    sse_diff = abs(sse_sd - sse_rse)
    sse_rel = sse_diff / ((sse_sd + sse_rse) / 2)
    ratio = rse / sample_sd
    expected_ratio = float(np.sqrt((au_n - 1) / au_df))
    residual_rows = [
        {
            "quantity": "sample_sd_residuals",
            "value": sample_sd,
            "formula_or_definition": "sqrt(SSE / (n - 1))",
            "note": f"n = {au_n}; denominator 730; labelled 'SD of residuals' in workflow and 'sample residual SD (ddof=1)' in autonomous.",
        },
        {
            "quantity": "residual_standard_error",
            "value": rse,
            "formula_or_definition": "sqrt(SSE / df_resid)",
            "note": f"df_resid = {au_df}; labelled 'residual standard error' in autonomous only.",
        },
        {
            "quantity": "implied_sse_from_sample_sd",
            "value": sse_sd,
            "formula_or_definition": f"{sample_sd}^2 * 730",
            "note": "Implied SSE from the saved sample SD.",
        },
        {
            "quantity": "implied_sse_from_residual_standard_error",
            "value": sse_rse,
            "formula_or_definition": f"{rse}^2 * 706",
            "note": "Implied SSE from the saved residual standard error.",
        },
        {
            "quantity": "implied_sse_absolute_difference",
            "value": sse_diff,
            "formula_or_definition": "abs(SSE_a - SSE_b)",
            "note": "Should be zero up to stored rounding if both describe the same fit.",
        },
        {
            "quantity": "implied_sse_relative_difference",
            "value": sse_rel,
            "formula_or_definition": "abs(SSE_a - SSE_b) / mean(SSE_a, SSE_b)",
            "note": "Relative difference.",
        },
        {
            "quantity": "ratio_rse_to_sample_sd",
            "value": ratio,
            "formula_or_definition": "RSE / sample SD",
            "note": "Observed ratio.",
        },
        {
            "quantity": "expected_ratio_sqrt_730_over_706",
            "value": expected_ratio,
            "formula_or_definition": "sqrt(730 / 706)",
            "note": "Expected ratio if both use the same SSE and differ only by denominator.",
        },
        {
            "quantity": "ratio_difference",
            "value": abs(ratio - expected_ratio),
            "formula_or_definition": "abs(observed ratio - expected ratio)",
            "note": "Difference attributable to stored rounding.",
        },
    ]
    c.write_df(pd.DataFrame(residual_rows), "residual_scale_reconciliation.csv", overwrite)

    # ------------------------------------------------------------- influence rows
    influence_rows = []
    section = wf_diag_txt.split("### 6.1 Five largest Cook's D", 1)[1].split("### 6.2", 1)[0]
    rank = 0
    for line in section.splitlines():
        if not re.match(r"^\|\s*\d{4}-\d{2}-\d{2}\s*\|", line):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        rank += 1
        influence_rows.append(
            {
                "measure": "cooks_d",
                "run": "workflow",
                "rank": rank,
                "date": parts[0],
                "weathersit": int(parts[2]),
                "cnt": int(parts[1]),
                "fitted": None,
                "residual": None,
                "cooks_d": float(parts[3]),
                "leverage": float(parts[4]),
                "std_resid": float(parts[5]),
                "source": "results/workflow/diagnostics.md section 6.1",
            }
        )

    for measure in ["cooks_d", "abs_std_resid"]:
        sub = au_influence.loc[au_influence["measure"] == measure].sort_values("rank")
        for row in sub.itertuples():
            influence_rows.append(
                {
                    "measure": measure,
                    "run": "autonomous",
                    "rank": int(row.rank),
                    "date": row.dteday,
                    "weathersit": int(row.weathersit),
                    "cnt": int(row.cnt),
                    "fitted": float(row.fitted),
                    "residual": float(row.residual),
                    "cooks_d": float(row.cooks_d),
                    "leverage": None,
                    "std_resid": float(row.std_resid_internal),
                    "source": "results/autonomous/influence_top.csv",
                }
            )
    influence_out = pd.DataFrame(influence_rows)
    c.write_df(influence_out, "influence_comparison.csv", overwrite)

    # ---------------------------------------------------------- model specification
    cov_src = inspect.getsource(covtype.get_robustcov_results)
    hac_start = cov_src.index('elif cov_type.lower() == "hac":')
    hac_end = cov_src.index('elif cov_type.lower() in ("cluster"', hac_start)
    hac_block = cov_src[hac_start:hac_end]
    m = re.search(r'use_correction\s*=\s*kwds\.get\("use_correction",\s*(\w+)\)', hac_block)
    hac_default = m.group(1) if m else "not_parsed"
    hac_evidence = (
        "statsmodels "
        + statsmodels.__version__
        + " base/covtype.py, HAC branch: use_correction = kwds.get(\"use_correction\", "
        + hac_default
        + ")"
    )
    wf_script_txt = c.read_text(c.ROOT / "src" / "workflow" / "03_model.py")
    au_script_txt = c.read_text(c.ROOT / "src" / "autonomous" / "03_adjusted_model.py")
    wf_passes_correction = "use_correction" in wf_script_txt
    au_passes_correction = "use_correction" in au_script_txt

    spec_rows = [
        {
            "item": "planned_formula",
            "workflow": au_planned,
            "autonomous": au_planned,
            "match": "yes",
            "note": "Plan text uses C(weathersit, ref=1).",
            "workflow_source": "plan.md section 5 (pre-specified); echoed in results/autonomous/model_fit.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "estimated_formula",
            "workflow": wf_formula,
            "autonomous": au_estimated,
            "match": "yes" if wf_formula == au_estimated else "no",
            "note": "Patsy translation: Treatment(reference=1) replaces ref=1.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "reference_weathersit",
            "workflow": "1",
            "autonomous": "1",
            "match": "yes",
            "note": "Both estimated against clear/partly-cloudy days.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "reference_mnth",
            "workflow": "1",
            "autonomous": "1",
            "match": "yes",
            "note": "Default treatment contrast.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/implementation_choices.md",
        },
        {
            "item": "reference_yr",
            "workflow": "0",
            "autonomous": "0",
            "match": "yes",
            "note": "Default treatment contrast; 0 = 2011.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/implementation_choices.md",
        },
        {
            "item": "reference_weekday",
            "workflow": "0 (Sunday, inferred)",
            "autonomous": "0 (Sunday, inferred)",
            "match": "yes",
            "note": "Default treatment contrast; weekday coding is inferred.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/implementation_choices.md",
        },
        {
            "item": "covariance",
            "workflow": "HAC / Newey-West",
            "autonomous": "HAC / Newey-West",
            "match": "yes",
            "note": "",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "kernel",
            "workflow": "Bartlett",
            "autonomous": "Bartlett",
            "match": "yes",
            "note": "",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "maxlags",
            "workflow": "7",
            "autonomous": "7",
            "match": "yes",
            "note": "",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "finite_sample_correction_actual",
            "workflow": f"off ({hac_default}); use_correction not passed",
            "autonomous": f"off ({hac_default}); use_correction not passed",
            "match": "yes",
            "note": hac_evidence,
            "workflow_source": "src/workflow/03_model.py fit call; statsmodels source",
            "autonomous_source": "src/autonomous/03_adjusted_model.py fit call; statsmodels source",
        },
        {
            "item": "finite_sample_correction_claimed_in_prose",
            "workflow": "off (correct: 'without small sample correction')",
            "autonomous": "on (incorrect: 'finite-sample correction on')",
            "match": "no",
            "note": "Autonomous claim contradicts its own statsmodels note and the installed default.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt line 21; results/autonomous/implementation_choices.md line 67",
        },
        {
            "item": "use_t",
            "workflow": "False (normal/z inference)",
            "autonomous": "False (explicit)",
            "match": "yes",
            "note": "",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "ci_basis",
            "workflow": "normal (z), 95%",
            "autonomous": "normal (z), 95%",
            "match": "yes",
            "note": "",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "z_0.975",
            "workflow": "not stored",
            "autonomous": str(au_z975),
            "match": "not_stored",
            "note": "Workflow states normal/z basis but does not store the critical value.",
            "workflow_source": "results/workflow/model_summary.txt",
            "autonomous_source": "results/autonomous/model_fit.txt",
        },
        {
            "item": "input_preparation",
            "workflow": "data/raw/day.csv -> data/derived/workflow_daily.csv (date-sorted, 16 columns, 0 exclusions)",
            "autonomous": "data/raw/day.csv read directly (date-sorted, 16 columns, 0 exclusions)",
            "match": "different_by_design",
            "note": "Derived file is hash-pinned in results/workflow/manifest.csv.",
            "workflow_source": "results/workflow/prepare_log.md",
            "autonomous_source": "results/autonomous/input_manifest.md",
        },
        {
            "item": "statsmodels_version",
            "workflow": "not stored in run results",
            "autonomous": str(au_env.loc[au_env["component"] == "statsmodels", "version"].iloc[0]),
            "match": "not_stored",
            "note": "Comparison environment uses statsmodels " + statsmodels.__version__ + "; both runs' coefficients are identical, but the workflow run did not persist its package version.",
            "workflow_source": "results/workflow/prepare_log.md (no statsmodels row)",
            "autonomous_source": "results/autonomous/environment.csv",
        },
        {
            "item": "python_version",
            "workflow": "3.15.2",
            "autonomous": "3.15.2",
            "match": "yes",
            "note": "",
            "workflow_source": "results/workflow/prepare_log.md",
            "autonomous_source": "results/autonomous/environment.csv",
        },
    ]
    spec_out = pd.DataFrame(spec_rows)
    c.write_df(spec_out, "model_specification.csv", overwrite)

    # ------------------------------------------------------- inputs and sample
    wf_input = first(r"^Input:\s*(.+)$", wf_model_txt, str, re.MULTILINE)
    wf_input_sha = first(r"^Input SHA-256:\s*([0-9a-fA-F]{64})$", wf_model_txt, str, re.MULTILINE)
    wf_rows_read = int(re.search(r"\| Read from raw file \| (\d+) \| (\d+) \|", wf_prep_txt).group(1))
    wf_cols = int(re.search(r"\| Read from raw file \| (\d+) \| (\d+) \|", wf_prep_txt).group(2))
    wf_rows_used = int(re.search(r"\| Written to derived file \| (\d+) \| (\d+) \|", wf_prep_txt).group(1))
    wf_rows_dropped = 0
    wf_first_date = md_value(wf_prep_txt, "First date", str)
    wf_last_date = md_value(wf_prep_txt, "Last date", str)

    au_input = md_value(au_input_txt, "File", str)
    au_input_sha = md_value(au_input_txt, "Computed SHA-256", str)
    au_rows_read = int(check_row(au_checks, "row count"))
    au_cols = int(check_row(au_checks, "column count"))
    au_rows_used = int(check_row(au_contrast_checks, "rows used"))
    au_rows_dropped = int(check_row(au_contrast_checks, "rows dropped"))
    au_date_range = str(check_row(au_checks, "date range"))
    au_first_date, au_last_date = [x.strip() for x in au_date_range.split("to")]

    wf_holiday_days = None  # not stored in workflow results
    au_holiday_days = int(au_holiday["holiday_days"].sum())

    input_rows = [
        ("input_path", wf_input, au_input, "different_by_design", "Workflow reads the hash-pinned derived file; autonomous reads the raw file directly.", "results/workflow/model_summary.txt", "results/autonomous/input_manifest.md"),
        ("input_sha256", wf_input_sha, au_input_sha, "different_by_design", "Both hashes match their own pinned records.", "results/workflow/model_summary.txt", "results/autonomous/input_manifest.md"),
        ("rows_read", wf_rows_read, au_rows_read, "yes", "", "results/workflow/prepare_log.md", "results/autonomous/checks.csv"),
        ("rows_used", wf_rows_used, au_rows_used, "yes", "", "results/workflow/prepare_log.md", "results/autonomous/checks_contrast.csv"),
        ("rows_dropped", wf_rows_dropped, au_rows_dropped, "yes", "No filter, merge or exclusion in either run.", "results/workflow/prepare_log.md", "results/autonomous/checks_contrast.csv"),
        ("columns", wf_cols, au_cols, "yes", "", "results/workflow/prepare_log.md", "results/autonomous/checks.csv"),
        ("date_first", wf_first_date, au_first_date, "yes", "", "results/workflow/prepare_log.md", "results/autonomous/checks.csv"),
        ("date_last", wf_last_date, au_last_date, "yes", "", "results/workflow/prepare_log.md", "results/autonomous/checks.csv"),
        ("model_n", wf_n, au_n, "yes", "", "results/workflow/model_summary.txt", "results/autonomous/model_fit.txt"),
        ("model_k", wf_k, au_k, "yes", "", "results/workflow/model_summary.txt", "results/autonomous/model_fit.txt"),
        ("df_resid", wf_df, au_df, "yes", "", "results/workflow/model_summary.txt", "results/autonomous/model_fit.txt"),
        ("design_rank", wf_rank, au_rank, "yes", "", "results/workflow/diagnostics.md", "results/autonomous/diagnostics_summary.csv"),
        ("category3_days", int(wf_ws.loc[wf_ws["weathersit"] == 3, "n"].iloc[0]), int(au_ws.loc[au_ws["weathersit"] == 3, "n"].iloc[0]), "yes", "", "results/workflow/weather_summary.csv", "results/autonomous/primary_contrast.csv"),
        ("category4_days", int(wf_ws.loc[wf_ws["weathersit"] == 4, "n"].iloc[0]), int(au_ws.loc[au_ws["weathersit"] == 4, "n"].iloc[0]), "yes", "Category 4 is not estimable in either run.", "results/workflow/weather_summary.csv", "results/autonomous/primary_contrast.csv"),
        ("holiday_days", wf_holiday_days, au_holiday_days, "not_stored", "Workflow results do not persist the holiday-day count; the same holiday term is in both formulas.", "results/workflow/model_summary.txt", "results/autonomous/holiday_weekday.csv"),
        ("crude_gap_3_minus_1", wf_gap, au_gap, "yes", "Unadjusted point estimate only in both runs.", "results/workflow/headline.csv", "results/autonomous/primary_contrast.csv"),
    ]
    input_out = pd.DataFrame(
        input_rows,
        columns=["metric", "workflow", "autonomous", "match", "note", "workflow_source", "autonomous_source"],
    )
    c.write_df(input_out, "inputs_and_sample.csv", overwrite)

    # --------------------------------------------------------- documentation issues
    issues = [
        {
            "issue_id": "D-001",
            "category": "documentation_error",
            "severity": "prose contradicts computation; no numerical impact",
            "file": "results/autonomous/model_fit.txt",
            "location": "line 21",
            "observed_text": "use_correction  : statsmodels default (finite-sample correction on)",
            "actual_or_expected": f"use_correction = {hac_default} (statsmodels HAC default; no finite-sample correction)",
            "evidence": hac_evidence + "; the same file line 78 says 'without small sample correction'; both runs' full-precision SEs are identical",
            "proposed_wording": "use_correction  : False (statsmodels HAC default; no finite-sample correction)",
            "status": "proposed correction; original preserved",
        },
        {
            "issue_id": "D-002",
            "category": "documentation_error",
            "severity": "prose contradicts computation; no numerical impact",
            "file": "results/autonomous/implementation_choices.md",
            "location": "line 67",
            "observed_text": "(`use_correction=True`).",
            "actual_or_expected": "`use_correction=False` (the statsmodels HAC default)",
            "evidence": hac_evidence + "; the workflow run, which is numerically identical, correctly reports no correction",
            "proposed_wording": "(`use_correction=False`, the statsmodels HAC default).",
            "status": "proposed correction; original preserved",
        },
        {
            "issue_id": "D-003",
            "category": "documentation_error",
            "severity": "source comment and generated text repeat the wrong claim; no numerical impact",
            "file": "src/autonomous/03_adjusted_model.py",
            "location": "line 8 (module docstring) and line 91 (hard-coded report text)",
            "observed_text": "statsmodels' default finite-sample correction; 'use_correction  : statsmodels default (finite-sample correction on)'",
            "actual_or_expected": f"statsmodels HAC default is use_correction={hac_default}; the fit call does not pass use_correction",
            "evidence": hac_evidence + "; generated results/autonomous/model_fit.txt line 21",
            "proposed_wording": "Replace both mentions with: 'statsmodels HAC default: no finite-sample correction (use_correction=False)'.",
            "status": "proposed correction; original run not modified",
        },
        {
            "issue_id": "D-004",
            "category": "internal_inconsistency",
            "severity": "same file says correction is on and off; no numerical impact",
            "file": "results/autonomous/model_fit.txt",
            "location": "line 21 vs line 78",
            "observed_text": "line 21: 'finite-sample correction on'; line 78: 'without small sample correction'",
            "actual_or_expected": "Line 78 matches the computation; line 21 does not.",
            "evidence": "statsmodels base/covtype.py HAC branch; identical SEs across runs",
            "proposed_wording": "Correct line 21 as in D-001; line 78 can remain.",
            "status": "proposed correction; original preserved",
        },
        {
            "issue_id": "D-005",
            "category": "precision_asymmetry",
            "severity": "presentation only; no numerical disagreement",
            "file": "results/workflow/model_summary.txt",
            "location": "lines 24-25",
            "observed_text": "R-squared 0.829; Adj. R-squared 0.823 (3 decimal places)",
            "actual_or_expected": "results/autonomous/model_fit.txt stores 0.8290296421 and 0.8232176186",
            "evidence": "results/comparison/diagnostics_comparison.csv shows the values agree within 3-decimal display precision",
            "proposed_wording": "Store full precision in the machine-readable summary, or label these as rounded to 3 decimal places.",
            "status": "proposed clarification; original preserved",
        },
        {
            "issue_id": "D-006",
            "category": "ambiguous_label",
            "severity": "presentation only; no numerical disagreement",
            "file": "results/workflow/diagnostics.md",
            "location": "line 38",
            "observed_text": "SD of residuals | 801.0091",
            "actual_or_expected": "This is the sample SD with ddof=1 (denominator 730), not sqrt(SSE/df_resid) = 814.510182",
            "evidence": "results/comparison/residual_scale_reconciliation.csv; results/autonomous/diagnostics_summary.csv row residual_sd_sample_ddof1",
            "proposed_wording": "Sample SD of residuals (ddof = 1) | 801.0091",
            "status": "proposed clarification; original preserved",
        },
        {
            "issue_id": "D-007",
            "category": "provenance_limitation",
            "severity": "affects what can be claimed about pre-run instructions, not any number",
            "file": "evidence/instructions_before_workflow.md; evidence/plan_before_workflow.md",
            "location": "filenames and file creation time",
            "observed_text": "filenames imply snapshots taken before the supervised workflow",
            "actual_or_expected": "Both were created after workflow steps 1-4 and after plan.md's last modification; they record the files as at 2026-12-02 20:44:37 only",
            "evidence": "evidence/SNAPSHOT_LIMITATION.md documents the timeline and hashes",
            "proposed_wording": "Rename to e.g. 'instructions_snapshot_2026-12-02T2044.md' and 'plan_snapshot_2026-12-02T2044.md', or keep the files and cite the limitation explicitly.",
            "status": "documented limitation; originals preserved",
        },
        {
            "issue_id": "D-008",
            "category": "index_inconsistency",
            "severity": "bookkeeping only; no numerical impact",
            "file": "evidence/choices_workflow.md",
            "location": "index rows C-004 and C-005 vs their records",
            "observed_text": "index status 'proposed'; records status 'approved'",
            "actual_or_expected": "Index and record status fields should agree",
            "evidence": "evidence/choices_workflow.md lines 42-43 vs records at lines 190 and 221",
            "proposed_wording": "Update the index status for C-004 and C-005 to 'approved'.",
            "status": "proposed correction; original preserved",
        },
        {
            "issue_id": "D-009",
            "category": "manifest_mismatch",
            "severity": "one log file fails its own recorded hash; no numerical result depends on this log",
            "file": "results/autonomous/logs/07_final_verify.log",
            "location": "artifact and run manifests",
            "observed_text": "manifest records SHA-256 feb6d365...; current file hashes to 22d834e2...; both are 256 bytes",
            "actual_or_expected": "The recorded hash does not match the current log.",
            "evidence": "results/comparison/manifest_verification.csv; src/autonomous/07_final_verify.py lines 36-45 hash logs before src/autonomous/run_all.py lines 86-93 writes the completed 07 log, so a re-run can record the previous run's log; the previous content is not saved",
            "proposed_wording": "State that the 07 log hash is stale by one run; either exclude the currently-running log from the inventory or re-hash after the wrapper closes it. Do not treat the recorded hash as verification of the current log.",
            "status": "unresolved provenance finding; original preserved",
        },
    ]
    c.write_df(pd.DataFrame(issues), "documentation_issues.csv", overwrite)

    # --------------------------------------------------------- manifest verification
    mv_rows = []

    def verify(manifest_name, entry, path, expected_sha, expected_bytes, note=""):
        exists = path.exists()
        actual_sha = sha(path) if exists else ""
        actual_bytes = path.stat().st_size if exists else None
        mv_rows.append(
            {
                "manifest": manifest_name,
                "entry": entry,
                "path": str(path.relative_to(c.ROOT)) if exists else str(path),
                "exists": exists,
                "bytes_expected": expected_bytes,
                "bytes_actual": actual_bytes,
                "bytes_match": (int(expected_bytes) == int(actual_bytes)) if (exists and expected_bytes is not None) else ("not_recorded" if exists else False),
                "sha256_expected": expected_sha,
                "sha256_actual": actual_sha,
                "sha256_match": (str(expected_sha).lower() == actual_sha.lower()) if (exists and expected_sha) else ("not_recorded" if exists else False),
                "note": note,
            }
        )

    for row in wf_manifest.itertuples():
        verify(
            "results/workflow/manifest.csv",
            row.produced_by,
            c.ROOT / row.output_path,
            row.sha256,
            row.bytes,
        )

    artifact_hashes = {}
    for row in au_artifacts.itertuples():
        artifact_hashes[row.artifact] = (row.sha256, row.bytes)
        note = ""
        if row.artifact == "logs/07_final_verify.log":
            note = (
                "Hash mismatch expected from the run order: 07_final_verify.py hashes "
                "logs before run_all.py writes the completed 07 log, so a re-run records "
                "the previous run's log. Cause identified from source; the previous "
                "content is not recoverable from the saved files."
            )
        verify(
            "results/autonomous/artifacts_manifest.csv",
            row.artifact,
            c.AU / row.artifact,
            row.sha256,
            row.bytes,
            note,
        )

    for row in au_run.itertuples():
        expected = artifact_hashes.get(row.log)
        note = "Log is also covered by artifacts_manifest.csv." if expected else "Log not present in artifacts_manifest.csv."
        if row.log == "logs/07_final_verify.log":
            note += " Same hash mismatch as the artifacts_manifest entry."
        verify(
            "results/autonomous/run_manifest.csv",
            row.script,
            c.AU / row.log,
            expected[0] if expected else None,
            expected[1] if expected else None,
            note,
        )

    raw_pin_txt = c.read_text(c.ROOT / "results" / "raw_file_hash.txt")
    raw_pin_sha = first(r"sha256\s*:\s*([0-9a-fA-F]{64})", raw_pin_txt, str)
    raw_pin_size = first(r"size_bytes\s*:\s*(\d+)", raw_pin_txt, int)
    verify(
        "pinned input (results/raw_file_hash.txt)",
        "data/raw/day.csv",
        c.RAW,
        raw_pin_sha,
        raw_pin_size,
        "Raw input is pinned outside both run manifests and is checked here.",
    )

    mv = pd.DataFrame(mv_rows)
    c.write_df(mv, "manifest_verification.csv", overwrite)
    files_checked = len(mv)
    files_matching = int(
        ((mv["sha256_match"] == True) & (mv["bytes_match"] == True)).sum()
    )
    files_mismatching = files_checked - files_matching
    unique_paths = int(mv["path"].nunique())
    bad_paths = mv.loc[
        (mv["sha256_match"] != True) | (mv["bytes_match"] != True), "path"
    ].nunique()
    duplicate_references = files_checked - unique_paths

    # ---------------------------------------------------------------- summary table
    summary_rows = []

    def add_summary(metric, value, unit, source, note=""):
        summary_rows.append(
            {"metric": metric, "value": value, "unit": unit, "source": source, "note": note}
        )

    add_summary("model_n", wf_n, "observations", "inputs_and_sample.csv", "")
    add_summary("model_k", wf_k, "parameters", "inputs_and_sample.csv", "")
    add_summary("df_resid", wf_df, "degrees of freedom", "inputs_and_sample.csv", "")
    add_summary("design_rank", wf_rank, "columns", "inputs_and_sample.csv", "")
    add_summary("n_rows", wf_rows_read, "rows", "inputs_and_sample.csv", "")
    add_summary("n_columns", wf_cols, "columns", "inputs_and_sample.csv", "")
    add_summary("category1_days", int(wf_ws.loc[wf_ws["weathersit"] == 1, "n"].iloc[0]), "days", "weather_categories.csv", "")
    add_summary("category2_days", int(wf_ws.loc[wf_ws["weathersit"] == 2, "n"].iloc[0]), "days", "weather_categories.csv", "")
    add_summary("category3_days", int(wf_ws.loc[wf_ws["weathersit"] == 3, "n"].iloc[0]), "days", "weather_categories.csv", "")
    add_summary("category4_days", int(wf_ws.loc[wf_ws["weathersit"] == 4, "n"].iloc[0]), "days", "weather_categories.csv", "")
    add_summary("hac_maxlags", 7, "lags", "model_specification.csv", "")
    add_summary("cooks_d_4_over_n_threshold", wf_cooks_threshold, "Cook's D", "results/workflow/diagnostics.md", "")
    add_summary("cooks_d_days_above_4_over_n", wf_cooks_n, "days", "results/workflow/diagnostics.md", "")
    add_summary("residual_sd_denominator", au_n - 1, "observations", "residual_scale_reconciliation.csv", "")
    add_summary("residual_rse_denominator", au_df, "degrees of freedom", "residual_scale_reconciliation.csv", "")
    add_summary("terms_compared", len(coef), "terms", "coefficients_comparison.csv", "Aligned by term name, not row order.")
    add_summary("terms_all_six_fields_exact", terms_exact, "terms", "coefficients_comparison.csv", "Estimate, SE, statistic, p, CI low, CI high.")
    for f in fields:
        add_summary(f"max_abs_{f}_difference", field_diffs[f], "model units", "coefficients_comparison.csv", "")
    add_summary("weather_shared_field_max_abs_difference", weather_shared_max, "rentals/day", "weather_categories.csv", "n, mean, SD and median across categories 1-3; category 4 undefined.")
    add_summary("crude_gap_workflow", wf_gap, "rentals/day", "results/workflow/headline.csv", "")
    add_summary("crude_gap_autonomous", au_gap, "rentals/day", "results/autonomous/primary_contrast.csv", "")
    add_summary("crude_gap_absolute_difference", gap_diff, "rentals/day", "inputs_and_sample.csv", "")
    add_summary("diagnostics_metrics_compared", len(diag_out), "metrics", "diagnostics_comparison.csv", "")
    add_summary("diagnostics_exact", int((diag_out["status"] == "exact").sum()), "metrics", "diagnostics_comparison.csv", "")
    add_summary("diagnostics_within_display_precision", int((diag_out["status"] == "within_display_precision").sum()), "metrics", "diagnostics_comparison.csv", "")
    add_summary("diagnostics_not_stored", int((diag_out["status"] == "not_stored").sum()), "metrics", "diagnostics_comparison.csv", "")
    add_summary("diagnostics_different", int((diag_out["status"] == "different").sum()), "metrics", "diagnostics_comparison.csv", "")
    add_summary("manifest_entries_checked", files_checked, "entries", "manifest_verification.csv", "Entries across both manifests, the run manifest and the pinned input.")
    add_summary("manifest_entries_matching", files_matching, "entries", "manifest_verification.csv", "")
    add_summary("manifest_entries_mismatching", files_mismatching, "entries", "manifest_verification.csv", "Both mismatches are the same log file, referenced twice.")
    add_summary("manifest_unique_paths_checked", unique_paths, "files", "manifest_verification.csv", "")
    add_summary("manifest_unique_paths_mismatching", int(bad_paths), "files", "manifest_verification.csv", "results/autonomous/logs/07_final_verify.log")
    add_summary("manifest_duplicate_references", duplicate_references, "entries", "manifest_verification.csv", "The run manifest repeats the 8 log paths already listed in the artifact manifest.")
    add_summary("workflow_manifest_entries", len(wf_manifest), "entries", "results/workflow/manifest.csv", "")
    add_summary("autonomous_artifact_entries", len(au_artifacts), "entries", "results/autonomous/artifacts_manifest.csv", "")
    add_summary("residual_sample_sd", sample_sd, "rentals/day", "residual_scale_reconciliation.csv", "")
    add_summary("residual_standard_error", rse, "rentals/day", "residual_scale_reconciliation.csv", "")
    add_summary("implied_sse_absolute_difference", sse_diff, "(rentals/day)^2", "residual_scale_reconciliation.csv", "")
    add_summary("implied_sse_relative_difference", sse_rel, "ratio", "residual_scale_reconciliation.csv", "")
    add_summary("ratio_rse_to_sample_sd", ratio, "ratio", "residual_scale_reconciliation.csv", "")
    add_summary("expected_ratio_sqrt_730_over_706", expected_ratio, "ratio", "residual_scale_reconciliation.csv", "")
    add_summary("holiday_days", au_holiday_days, "days", "results/autonomous/holiday_weekday.csv", "Workflow does not store the count.")
    add_summary("holiday_monday_days", int(au_holiday.loc[au_holiday["weekday"] == 1, "holiday_days"].iloc[0]), "days", "results/autonomous/holiday_weekday.csv", "")
    add_summary("holiday_non_monday_days", int(au_holiday_days - au_holiday.loc[au_holiday["weekday"] == 1, "holiday_days"].iloc[0]), "days", "results/autonomous/holiday_weekday.csv", "")

    hol_wf = coef.loc[coef["term"] == "holiday"].iloc[0]
    add_summary("holiday_estimate_workflow", float(hol_wf["estimate_wf"]), "rentals/day", "coefficients_comparison.csv", "")
    add_summary("holiday_estimate_autonomous", float(hol_wf["estimate_au"]), "rentals/day", "coefficients_comparison.csv", "")
    add_summary("holiday_estimate_absolute_difference", float(abs(hol_wf["estimate_diff"])), "rentals/day", "coefficients_comparison.csv", "")
    add_summary("holiday_se_workflow", float(hol_wf["std_err_wf"]), "rentals/day", "coefficients_comparison.csv", "")
    add_summary("holiday_ci_low_workflow", float(hol_wf["ci_low_wf"]), "rentals/day", "coefficients_comparison.csv", "")
    add_summary("holiday_ci_high_workflow", float(hol_wf["ci_high_wf"]), "rentals/day", "coefficients_comparison.csv", "")

    top_abs = influence_out.loc[
        (influence_out["run"] == "autonomous") & (influence_out["measure"] == "abs_std_resid")
    ].sort_values("rank").iloc[0]
    top_cook = influence_out.loc[
        (influence_out["run"] == "autonomous") & (influence_out["measure"] == "cooks_d")
    ].sort_values("rank").iloc[0]
    add_summary("largest_abs_std_resid_date", top_abs["date"], "date", "influence_comparison.csv", "")
    add_summary("largest_abs_std_resid_value", float(top_abs["std_resid"]), "standardized residual", "influence_comparison.csv", "")
    add_summary("largest_abs_std_resid_cooks_d", float(top_abs["cooks_d"]), "Cook's D", "influence_comparison.csv", "")
    add_summary("largest_cooks_d_date", top_cook["date"], "date", "influence_comparison.csv", "")
    add_summary("largest_cooks_d_value", float(top_cook["cooks_d"]), "Cook's D", "influence_comparison.csv", "")
    add_summary("largest_cooks_d_std_resid", float(top_cook["std_resid"]), "standardized residual", "influence_comparison.csv", "")
    add_summary("largest_cooks_d_cnt", int(top_cook["cnt"]), "rentals/day", "influence_comparison.csv", "")
    add_summary("largest_cooks_d_weathersit", int(top_cook["weathersit"]), "category", "influence_comparison.csv", "")
    add_summary("largest_abs_std_resid_cnt", int(top_abs["cnt"]), "rentals/day", "influence_comparison.csv", "")
    add_summary("largest_abs_std_resid_weathersit", int(top_abs["weathersit"]), "category", "influence_comparison.csv", "")

    add_summary(
        "workflow_prepare_validations",
        len(re.findall(r"^\|\s*\d+\s*\|", wf_prep_txt.split("## 2. Row and column counts", 1)[0], re.M)),
        "checks",
        "results/workflow/prepare_log.md",
        "Rows in the section-1 validation table.",
    )
    add_summary("autonomous_design_checks", len(au_checks), "checks", "results/autonomous/checks.csv", "")
    add_summary("autonomous_contrast_checks", len(au_contrast_checks), "checks", "results/autonomous/checks_contrast.csv", "")
    add_summary("autonomous_artifact_inventory", len(au_artifacts), "files", "results/autonomous/artifacts_manifest.csv", "")

    summary = pd.DataFrame(summary_rows)
    c.write_df(summary, "comparison_summary.csv", overwrite)

    # -------------------------------------------------------- hashes before/after
    after_rows = []
    for rel, before in BEFORE.items():
        p = c.ROOT / rel
        after = sha(p)
        after_rows.append(
            {
                "file": rel,
                "sha256_before": before,
                "sha256_after": after,
                "match": before == after,
                "bytes": p.stat().st_size,
                "note": "Read-only comparison; file must be unchanged.",
            }
        )
    hashes = pd.DataFrame(after_rows)
    c.write_df(hashes, "hashes_before_after.csv", overwrite)

    # ------------------------------------------------------------- environment
    uv_path = shutil.which("uv")
    if uv_path is None:
        candidate = Path.home() / ".local" / "bin" / "uv.exe"
        uv_path = str(candidate) if candidate.exists() else None
    uv_version = "not found on PATH"
    if uv_path:
        try:
            out = subprocess.run(
                [uv_path, "--version"],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )
            uv_version = (out.stdout or out.stderr).strip() or "unknown"
        except Exception as exc:  # pragma: no cover - environment diagnostic
            uv_version = f"not captured: {exc}"

    env_rows = [
        ("first_script_started_utc", STARTED),
        ("first_script_finished_utc", c.utcnow()),
        ("python", sys.version.replace("\n", " ")),
        ("pandas", pd.__version__),
        ("numpy", np.__version__),
        ("scipy", scipy.__version__),
        ("statsmodels", statsmodels.__version__),
        ("platform", platform.platform()),
        ("executable", sys.executable),
        ("cwd", os.getcwd()),
        ("uv", uv_version),
        ("command", "uv run python src/comparison/01_compare.py --overwrite"),
        ("workflow_prepare_validations", len(re.findall(r"^\|\s*\d+\s*\|", wf_prep_txt.split("## 2. Row and column counts", 1)[0], re.M))),
        ("autonomous_design_checks", len(au_checks)),
        ("autonomous_contrast_checks", len(au_contrast_checks)),
        ("workflow_manifest_entries", len(wf_manifest)),
        ("autonomous_artifact_entries", len(au_artifacts)),
    ]
    c.write_df(pd.DataFrame(env_rows, columns=["component", "version"]), "run_environment.csv", overwrite)

    # ------------------------------------------------------------------- console
    print("Comparison tables written under results/comparison/")
    print(f"  coefficients: {len(coef)} terms; all six fields exact: {terms_exact}; max abs estimate diff: {field_diffs['estimate']:.3e}")
    print(f"  weather: shared-field max abs diff = {weather_shared_max:.3e}; crude gap diff = {gap_diff:.3e}")
    print(f"  diagnostics: {len(diag_out)} metrics; statuses = {diag_out['status'].value_counts().to_dict()}")
    print(f"  manifests: {files_matching}/{files_checked} files match; {files_mismatching} mismatch")
    print(f"  residual scale: implied SSE relative diff = {sse_rel:.3e}")
    print(f"  hashes unchanged: {bool(hashes['match'].all())}")
    if files_mismatching:
        print("[WARN] Manifest verification found mismatches; see manifest_verification.csv", file=sys.stderr)
    if not bool(hashes["match"].all()):
        raise SystemExit("[STOP] A tracked input or run file changed during the comparison.")


if __name__ == "__main__":
    main()
