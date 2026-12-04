"""Step 04 - diagnostics for the adjusted model, reported and not "fixed".

Diagnostics: design-matrix rank and condition number, residual patterns
(plots already produced in step 03), Durbin-Watson, Breusch-Godfrey with
nlags = 7, fitted-value range including any negative fitted values, and the
influence of extreme `cnt` observations (top 5 by Cook's D and top 5 by
absolute internally standardized residual). No observation is removed and the
model is not refitted with a different specification.

Writes: results/autonomous/diagnostics_autonomous.md,
        results/autonomous/influence_top.csv,
        results/autonomous/diagnostics_summary.csv
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import acorr_breusch_godfrey
from statsmodels.stats.stattools import durbin_watson

import _common as c


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    d = pd.read_csv(c.RAW, parse_dates=["dteday"]).sort_values("dteday").reset_index(drop=True)
    res = smf.ols(c.FORMULA, data=d).fit(
        cov_type="HAC", cov_kwds={"maxlags": 7, "kernel": "bartlett"}, use_t=False
    )

    # Confirm the refit is the same model that step 03 wrote to disk.
    prev = pd.read_csv(c.OUT / "coefficients.csv")
    cur = pd.Series(res.params.values, index=res.params.index)
    prev_s = pd.Series(prev["estimate"].values, index=prev["term"])
    aligned = cur.reindex(prev_s.index)
    max_param_diff = float(np.max(np.abs(aligned.values - prev_s.values)))

    exog = np.asarray(res.model.exog, dtype=float)
    rank = int(np.linalg.matrix_rank(exog))
    cond = float(np.linalg.cond(exog))

    fitted = res.fittedvalues
    resid = res.resid
    min_fitted = float(fitted.min())
    n_negative_fitted = int((fitted < 0).sum())

    dw = float(durbin_watson(resid))
    bg_stat, bg_p, bg_f, bg_fp = acorr_breusch_godfrey(res, nlags=7)

    infl = res.get_influence()
    cooks = infl.cooks_distance[0]
    std_res = infl.resid_studentized_internal

    base = pd.DataFrame({
        "row_index": np.arange(len(d)),
        "dteday": d["dteday"].dt.strftime("%Y-%m-%d"),
        "weathersit": d["weathersit"],
        "cnt": d["cnt"],
        "fitted": fitted.values,
        "residual": resid.values,
        "cooks_d": cooks,
        "std_resid_internal": std_res,
    })

    top_cooks = base.sort_values("cooks_d", ascending=False).head(5).copy()
    top_cooks.insert(0, "measure", "cooks_d")
    top_cooks.insert(1, "rank", range(1, 6))
    top_std = base.assign(abs_std=base["std_resid_internal"].abs()) \
        .sort_values("abs_std", ascending=False).head(5).drop(columns="abs_std").copy()
    top_std.insert(0, "measure", "abs_std_resid")
    top_std.insert(1, "rank", range(1, 6))
    influence = pd.concat([top_cooks, top_std], ignore_index=True)
    influence = influence[["measure", "rank", "row_index", "dteday", "weathersit", "cnt",
                           "fitted", "residual", "cooks_d", "std_resid_internal"]]
    c.write_df(influence, "influence_top.csv", overwrite)

    overlap = len(set(top_cooks["row_index"]) & set(top_std["row_index"]))
    cooks_threshold = 4.0 / len(d)

    summary = pd.DataFrame([
        {"diagnostic": "design_matrix_rank", "value": rank, "note": "equals 25 columns"},
        {"diagnostic": "condition_number_2norm", "value": f"{cond:.6f}", "note": "scale-dependent"},
        {"diagnostic": "durbin_watson", "value": f"{dw:.6f}", "note": "2.0 = no first-order autocorrelation"},
        {"diagnostic": "breusch_godfrey_lm_stat", "value": f"{bg_stat:.6f}", "note": "nlags=7"},
        {"diagnostic": "breusch_godfrey_lm_p", "value": f"{bg_p:.6g}", "note": "chi2, df=7"},
        {"diagnostic": "breusch_godfrey_f_stat", "value": f"{bg_f:.6f}", "note": "nlags=7"},
        {"diagnostic": "breusch_godfrey_f_p", "value": f"{bg_fp:.6g}", "note": "F version"},
        {"diagnostic": "min_fitted_cnt", "value": f"{min_fitted:.6f}", "note": "rentals/day"},
        {"diagnostic": "n_negative_fitted", "value": n_negative_fitted, "note": "linear model can predict below zero"},
        {"diagnostic": "residual_mean", "value": f"{float(resid.mean()):.6e}", "note": "OLS with intercept"},
        {"diagnostic": "residual_sd_sample_ddof1", "value": f"{float(resid.std(ddof=1)):.6f}", "note": "sample SD, rentals/day"},
        {"diagnostic": "max_abs_residual", "value": f"{float(resid.abs().max()):.6f}", "note": "rentals/day"},
        {"diagnostic": "max_cooks_d", "value": f"{float(np.max(cooks)):.6f}", "note": f"4/n = {cooks_threshold:.6f}"},
        {"diagnostic": "n_cooks_above_4_over_n", "value": int((cooks > cooks_threshold).sum()), "note": "reported only"},
        {"diagnostic": "max_param_diff_vs_step03", "value": f"{max_param_diff:.3e}", "note": "same specification refit"},
    ])
    c.write_df(summary, "diagnostics_summary.csv", overwrite)

    L = []
    L.append("# Diagnostics - adjusted model (autonomous run)")
    L.append("")
    L.append(f"Produced by `src/autonomous/04_diagnostics.py` at {c.utcnow()}.")
    L.append("")
    L.append("Diagnostics are **reported, not acted on**. No observation was removed, no")
    L.append("variable was changed, and no alternative specification was fitted in")
    L.append("response to these numbers.")
    L.append("")
    L.append("## Identity with the fitted model")
    L.append("")
    L.append(f"The step-03 coefficients were re-derived from the same specification; the")
    L.append(f"maximum absolute difference is {max_param_diff:.3e}. The diagnostic fit is")
    L.append("therefore the reported model, not a variant.")
    L.append("")
    L.append("## Design matrix")
    L.append("")
    L.append(f"- Rank: {rank} of 25 columns, so no exact collinearity.")
    L.append(f"- Condition number (2-norm): {cond:.3f}. This depends on column scaling")
    L.append("  (0/1 dummies, normalized weather covariates) and is a diagnostic, not a")
    L.append("  pass/fail threshold.")
    L.append("")
    L.append("## Serial correlation")
    L.append("")
    L.append(f"- Durbin-Watson: {dw:.3f} (2.0 indicates no first-order autocorrelation).")
    L.append(f"- Breusch-Godfrey LM, nlags = 7: statistic {bg_stat:.3f}, p = {bg_p:.3g}")
    L.append(f"  (chi-square, df = 7). F version: {bg_f:.3f}, p = {bg_fp:.3g}.")
    L.append("")
    L.append("HAC(maxlags = 7) standard errors are a limited adjustment for the")
    L.append("serial-correlation and heteroskedasticity patterns these tests describe;")
    L.append("they do not repair a mis-specified mean function.")
    L.append("")
    L.append("## Residual patterns")
    L.append("")
    L.append("- `results/autonomous/figures/residuals_vs_fitted.png`")
    L.append("- `results/autonomous/figures/residuals_vs_date.png`")
    L.append("")
    L.append(f"Residual mean {float(resid.mean()):.3e}; sample residual SD (ddof = 1) "
             f"{float(resid.std(ddof=1)):,.1f} rentals/day; largest absolute residual "
             f"{float(resid.abs().max()):,.1f}.")
    L.append("No smoothing, transformation or outlier removal follows from these plots.")
    L.append("")
    L.append("## Fitted values")
    L.append("")
    L.append(f"- Minimum fitted value: {min_fitted:,.3f} rentals/day.")
    L.append(f"- Negative fitted values: {n_negative_fitted}.")
    L.append("")
    if n_negative_fitted == 0:
        L.append("No negative fitted values occurred in this sample, but an additive linear")
        L.append("model can produce them in principle; that remains a limitation of the")
        L.append("specification, not a property established for all data.")
    else:
        L.append("Negative fitted values occurred. They are reported as a limitation of an")
        L.append("additive linear model for a count outcome and were not corrected.")
    L.append("")
    L.append("## Influence of extreme `cnt` values")
    L.append("")
    L.append(f"Top 5 by Cook's D and top 5 by absolute internally standardized residual are")
    L.append(f"listed; {overlap} observations appear in both lists. {int((cooks > cooks_threshold).sum())}")
    L.append(f"observations exceed the common 4/n = {cooks_threshold:.4f} Cook's D reference")
    L.append("level. All are retained: dropping them would be a specification change.")
    L.append("")
    L.append("| Measure | Rank | Date | weathersit | cnt | Fitted | Residual | Cook's D | Std resid |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in influence.itertuples():
        L.append(f"| {r.measure} | {r.rank} | {r.dteday} | {r.weathersit} | {r.cnt} | "
                 f"{r.fitted:,.1f} | {r.residual:,.1f} | {r.cooks_d:.4f} | {r.std_resid_internal:.3f} |")
    L.append("")
    L.append("Source: `results/autonomous/influence_top.csv`,")
    L.append("`results/autonomous/diagnostics_summary.csv`.")
    L.append("")
    L.append("## Small groups")
    L.append("")
    L.append("Thin and empty cross-tabulation cells are tallied in")
    L.append("`results/autonomous/thin_cells.csv` and summarised in `design_checks.md`.")
    L.append("They are a property of the design, not a defect to be repaired.")
    L.append("")

    c.write_text("diagnostics_autonomous.md", "\n".join(L) + "\n", overwrite)

    print(f"rank={rank} cond={cond:.3f} dw={dw:.6f} bg_lm={bg_stat:.6f} bg_p={bg_p:.6g}")
    print(f"min_fitted={min_fitted:.3f} n_negative_fitted={n_negative_fitted} "
          f"max_param_diff={max_param_diff:.3e}")


if __name__ == "__main__":
    main()
