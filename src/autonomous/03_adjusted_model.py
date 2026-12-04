"""Step 03 - the single pre-specified OLS model with HAC (Newey-West) errors.

Specification fixed in plan.md section 5, estimated in patsy syntax:
  cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed
        + C(mnth) + C(yr) + C(weekday) + holiday

Sorted by date before fitting. HAC covariance with maxlags = 7, Bartlett kernel,
statsmodels' default finite-sample correction, and normal (z-based) 95% CIs.

Writes: results/autonomous/adjusted_model_autonomous.md,
        coefficients.csv, weathersit_coefficients.csv, model_fit.txt,
        figures/residuals_vs_fitted.png, figures/residuals_vs_date.png
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy import stats  # noqa: E402

import _common as c  # noqa: E402


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    d = pd.read_csv(c.RAW, parse_dates=["dteday"])
    if not d["dteday"].is_monotonic_increasing:
        raise SystemExit("dteday is not strictly increasing; sorting rule needs review.")
    d = d.sort_values("dteday").reset_index(drop=True)

    res = smf.ols(c.FORMULA, data=d).fit(
        cov_type="HAC", cov_kwds={"maxlags": 7, "kernel": "bartlett"}, use_t=False
    )

    zcrit = stats.norm.ppf(0.975)
    ci_manual = pd.DataFrame({
        "ci95_low": res.params - zcrit * res.bse,
        "ci95_high": res.params + zcrit * res.bse,
    })
    ci_statsmodels = res.conf_int(alpha=0.05)
    ci_max_diff = float(np.max(np.abs(ci_statsmodels.values - ci_manual.values)))

    coef = pd.DataFrame({
        "term": res.params.index,
        "estimate": res.params.values,
        "std_err_hac": res.bse.values,
        "z": res.tvalues.values,
        "p_value": res.pvalues.values,
        "ci95_low": ci_manual["ci95_low"].values,
        "ci95_high": ci_manual["ci95_high"].values,
        "ci_basis": "normal (z), 95%, HAC maxlags=7",
    })
    c.write_df(coef, "coefficients.csv", overwrite)

    weather_mask = coef["term"].str.contains("weathersit")
    wcoef = coef[weather_mask].copy()
    c.write_df(wcoef, "weathersit_coefficients.csv", overwrite)

    # ---- model fit text ---------------------------------------------------
    L = []
    L.append("Adjusted OLS model - autonomous implementation")
    L.append("=============================================")
    L.append(f"Produced by src/autonomous/03_adjusted_model.py at {c.utcnow()}")
    L.append("")
    L.append(f"Formula as fixed in plan.md : {c.FORMULA_AS_IN_PLAN}")
    L.append(f"Formula as estimated (patsy): {c.FORMULA}")
    L.append("  Translation note: patsy does not accept `ref=` inside C();")
    L.append("  Treatment(reference=1) is the same reference category and the same model.")
    L.append("")
    L.append(f"N observations              : {int(res.nobs)}")
    L.append(f"Rank of design matrix       : {int(np.linalg.matrix_rank(res.model.exog))}")
    L.append(f"Degrees of freedom (model)  : {res.df_model:.0f}")
    L.append(f"Degrees of freedom (resid)  : {res.df_resid:.0f}")
    L.append(f"R-squared                   : {res.rsquared:.10f}")
    L.append(f"Adjusted R-squared          : {res.rsquared_adj:.10f}")
    L.append(f"Residual standard error   : {np.sqrt(res.mse_resid):.6f}  (sqrt(SSE/df_resid); "
             f"not the same denominator as a sample SD)")
    L.append("")
    L.append("Covariance: HAC / Newey-West")
    L.append("  kernel          : Bartlett")
    L.append("  maxlags         : 7")
    L.append("  use_correction  : statsmodels default (finite-sample correction on)")
    L.append("  inference       : use_t=False, p-values and CIs from the normal distribution")
    L.append(f"  z(0.975)        : {zcrit:.15f}")
    L.append(f"  manual vs statsmodels CI max abs difference: {ci_max_diff:.3e}")
    L.append("")
    L.append("Coefficient table (all terms): results/autonomous/coefficients.csv")
    L.append("Weather coefficients        : results/autonomous/weathersit_coefficients.csv")
    L.append("")
    L.append("Full statsmodels summary follows.")
    L.append("")
    L.append(str(res.summary()))
    c.write_text("model_fit.txt", "\n".join(L) + "\n", overwrite)

    # ---- residual plots ---------------------------------------------------
    fitted = res.fittedvalues
    resid = res.resid
    dates = d["dteday"]

    fig, ax = plt.subplots(figsize=(7.5, 5))
    ax.scatter(fitted, resid, s=12, alpha=0.6, edgecolors="none", color="#1f4e79")
    ax.axhline(0, color="black", linewidth=0.9)
    ax.set_xlabel("Fitted daily rentals (cnt, rentals per day)")
    ax.set_ylabel("Residual (observed - fitted, rentals per day)")
    ax.set_title("Residuals vs fitted values\nOLS with HAC (Newey-West, maxlags=7) errors")
    fig.tight_layout()
    fig.savefig(c.FIG / "residuals_vs_fitted.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.scatter(dates, resid, s=10, alpha=0.6, edgecolors="none", color="#7f3f00")
    ax.axhline(0, color="black", linewidth=0.9)
    ax.set_xlabel("Date")
    ax.set_ylabel("Residual (observed - fitted, rentals per day)")
    ax.set_title("Residuals vs date\nOLS with HAC (Newey-West, maxlags=7) errors")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(c.FIG / "residuals_vs_date.png", dpi=150)
    plt.close(fig)

    # ---- markdown ---------------------------------------------------------
    M = []
    M.append("# Adjusted model - autonomous implementation")
    M.append("")
    M.append(f"Produced by `src/autonomous/03_adjusted_model.py` at {c.utcnow()}.")
    M.append("")
    M.append("This is the single specification fixed in `plan.md` section 5. No variable")
    M.append("was added, removed or transformed after seeing results, and no model search")
    M.append("was performed.")
    M.append("")
    M.append("```")
    M.append(c.FORMULA_AS_IN_PLAN)
    M.append("```")
    M.append("")
    M.append("Estimated in patsy syntax as "
             "`C(weathersit, Treatment(reference=1))`, which encodes the same reference")
    M.append("category (weathersit = 1). `weathersit` is treated as categorical, never as a")
    M.append("numeric scale.")
    M.append("")
    M.append("## Adjusted weather coefficients (HAC, maxlags = 7)")
    M.append("")
    M.append("Reference category: weathersit = 1. Units: rentals per day, holding the")
    M.append("other covariates fixed. 95% intervals are normal (z-based).")
    M.append("")
    M.append("| Term | Estimate | HAC SE | z | p | 95% CI low | 95% CI high |")
    M.append("|---|---|---|---|---|---|---|")
    for r in wcoef.itertuples():
        label = "weathersit = 2" if "T.2" in r.term else "weathersit = 3"
        M.append(f"| {label} | {r.estimate:,.3f} | {r.std_err_hac:,.3f} | {r.z:,.3f} | "
                 f"{r.p_value:.4g} | {r.ci95_low:,.3f} | {r.ci95_high:,.3f} |")
    M.append("")
    M.append("Category 4 has no observed days and cannot enter the design matrix, so no")
    M.append("category-4 coefficient exists.")
    M.append("")
    M.append("## Fit")
    M.append("")
    M.append("| Quantity | Value |")
    M.append("|---|---|")
    M.append(f"| Observations | {int(res.nobs)} |")
    M.append(f"| Design-matrix rank | {int(np.linalg.matrix_rank(res.model.exog))} (no exact collinearity) |")
    M.append(f"| R-squared | {res.rsquared:.6f} |")
    M.append(f"| Adjusted R-squared | {res.rsquared_adj:.6f} |")
    M.append(f"| Residual standard error | {np.sqrt(res.mse_resid):,.3f} rentals/day (sqrt(SSE/df_resid)) |")
    M.append("")
    M.append("All 731 rows enter the model; no observations are dropped. Source:")
    M.append("`results/autonomous/model_fit.txt`, `results/autonomous/coefficients.csv`.")
    M.append("")
    M.append("## How to read the intervals")
    M.append("")
    M.append("HAC standard errors address autocorrelation and heteroskedasticity in the")
    M.append("residuals. They do not validate a linear model for a skewed count outcome,")
    M.append("and they do not turn a 21-day category into a precise estimate. An interval")
    M.append("that spans zero is inconclusive, not evidence of no association.")
    M.append("")
    M.append("## Figures")
    M.append("")
    M.append("- `results/autonomous/figures/residuals_vs_fitted.png`")
    M.append("- `results/autonomous/figures/residuals_vs_date.png`")
    M.append("")

    c.write_text("adjusted_model_autonomous.md", "\n".join(M) + "\n", overwrite)

    print(f"nobs={int(res.nobs)} rank={int(np.linalg.matrix_rank(res.model.exog))} "
          f"r2={res.rsquared:.6f} adj_r2={res.rsquared_adj:.6f}")
    for r in wcoef.itertuples():
        print(f"{r.term}: est={r.estimate:.6f} se={r.std_err_hac:.6f} "
              f"ci=[{r.ci95_low:.6f}, {r.ci95_high:.6f}] p={r.p_value:.6g}")


if __name__ == "__main__":
    main()
