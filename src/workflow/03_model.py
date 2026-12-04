#!/usr/bin/env python
"""Step 3 of the supervised workflow: the fixed OLS model with HAC errors.

Reads ``data/derived/workflow_daily.csv`` and fits exactly one specification:

    cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed
          + C(mnth) + C(yr) + C(weekday) + holiday

with Newey-West (HAC) standard errors, Bartlett kernel, ``maxlags = 7``.
No model search, no variable selection, no row removal.

Writes:

    results/workflow/coefficients.csv
    results/workflow/model_summary.txt
    results/workflow/diagnostics.md
    results/workflow/residuals_vs_fitted.png
    results/workflow/residuals_vs_date.png

Run from the repository root:

    uv run python src/workflow/03_model.py

Related choices: C-007, C-008, C-009, C-010, C-011, C-012, C-019.
"""

from __future__ import annotations

import calendar
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.diagnostic import acorr_breusch_godfrey
from statsmodels.stats.stattools import durbin_watson

import _manifest

ROOT = Path(__file__).resolve().parents[2]
DERIVED = ROOT / "data" / "derived" / "workflow_daily.csv"
COEF = ROOT / "results" / "workflow" / "coefficients.csv"
SUMMARY_TXT = ROOT / "results" / "workflow" / "model_summary.txt"
DIAG = ROOT / "results" / "workflow" / "diagnostics.md"
FIG_FITTED = ROOT / "results" / "workflow" / "residuals_vs_fitted.png"
FIG_DATE = ROOT / "results" / "workflow" / "residuals_vs_date.png"

FORMULA = (
    "cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed "
    "+ C(mnth) + C(yr) + C(weekday) + holiday"
)
EXPECTED_ROWS = 731
MAXLAGS = 7
WEEKDAY_NAMES = {
    0: "Sunday",
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
}


class ValidationError(RuntimeError):
    """Raised when the input or the fitted model violates the agreed conditions."""


def check(name: str, expected: object, observed: object, ok: bool) -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {observed}")
    if not ok:
        raise ValidationError(f"{name} — expected {expected}, observed {observed}")


def sha256_file(path: Path) -> str:
    import hashlib

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def md_table(header: list[str], rows: list[list[object]]) -> list[str]:
    out = ["| " + " | ".join(header) + " |"]
    out.append("|" + "|".join(["---"] * len(header)) + "|")
    for row in rows:
        out.append("| " + " | ".join(str(cell) for cell in row) + " |")
    return out


def main() -> int:
    try:
        return run()
    except ValidationError as exc:
        print(f"[STOP] {exc}", file=sys.stderr)
        print("No output was published for this step.", file=sys.stderr)
        return 1


def run() -> int:
    if not DERIVED.is_file():
        raise ValidationError(
            f"derived input missing: {DERIVED.relative_to(ROOT).as_posix()}; run step 1 first"
        )

    df = pd.read_csv(DERIVED)
    df["date"] = pd.to_datetime(df["dteday"], format="%Y-%m-%d", errors="coerce")

    rows, columns = df.shape
    check("Row count", EXPECTED_ROWS, rows, rows == EXPECTED_ROWS)
    check("Unparseable dates", 0, int(df["date"].isna().sum()), int(df["date"].isna().sum()) == 0)
    check("Dates strictly increasing", "yes", "yes" if df["date"].is_monotonic_increasing else "no", df["date"].is_monotonic_increasing)

    model_columns = ["cnt", "weathersit", "temp", "hum", "windspeed", "mnth", "yr", "weekday", "holiday"]
    missing_columns = [column for column in model_columns if column not in df.columns]
    check("Model columns present", "all", "all" if not missing_columns else missing_columns, not missing_columns)

    missing_cells = int(df[model_columns].isna().sum().sum())
    check("Missing model cells", 0, missing_cells, missing_cells == 0)

    observed_categories = sorted(df["weathersit"].unique().tolist())
    check("Observed weathersit categories", "[1, 2, 3]", observed_categories, observed_categories == [1, 2, 3])

    # --- the one agreed model ----------------------------------------------
    model = smf.ols(FORMULA, data=df)
    results = model.fit(cov_type="HAC", cov_kwds={"maxlags": MAXLAGS})

    n = int(results.nobs)
    check("Model sample size", EXPECTED_ROWS, n, n == EXPECTED_ROWS)

    exog = results.model.exog
    k = int(exog.shape[1])
    rank = int(np.linalg.matrix_rank(exog))
    df_resid = int(results.df_resid)
    check("Design matrix full rank", k, rank, rank == k)

    cond_number = float(results.condition_number)
    ci = results.conf_int(alpha=0.05)
    ci_basis = "t, 95%" if getattr(results, "use_t", False) else "normal (z), 95%"

    coef_table = pd.DataFrame(
        {
            "term": results.params.index,
            "estimate": results.params.to_numpy(),
            "std_err_hac": results.bse.to_numpy(),
            "statistic": results.tvalues.to_numpy(),
            "p_value": results.pvalues.to_numpy(),
            "ci_95_low": ci.iloc[:, 0].to_numpy(),
            "ci_95_high": ci.iloc[:, 1].to_numpy(),
        }
    )
    coef_table["ci_basis"] = ci_basis
    is_weather = coef_table["term"].str.startswith("C(weathersit")
    coef_table["is_weather_term"] = is_weather
    coef_table["note"] = np.where(
        is_weather, "adjusted difference vs weathersit = 1 (reference)", ""
    )
    coef_table = coef_table[
        [
            "term",
            "estimate",
            "std_err_hac",
            "statistic",
            "p_value",
            "ci_95_low",
            "ci_95_high",
            "ci_basis",
            "is_weather_term",
            "note",
        ]
    ]
    COEF.parent.mkdir(parents=True, exist_ok=True)
    coef_table.to_csv(COEF, index=False, encoding="utf-8", lineterminator="\n")

    # --- residuals, influence, serial correlation ---------------------------
    resid = results.resid.to_numpy()
    fitted = results.fittedvalues.to_numpy()
    negative_fitted = int((fitted < 0).sum())
    min_fitted = float(fitted.min())

    dw = float(durbin_watson(results.resid))

    bg = acorr_breusch_godfrey(results, nlags=MAXLAGS, result_object=False)
    if isinstance(bg, tuple):
        bg_lm, bg_lm_p, bg_f, bg_f_p = bg
    else:  # newer statsmodels returns a result object
        bg_lm, bg_lm_p = float(bg.lm_stat), float(bg.lm_pval)
        bg_f, bg_f_p = float(bg.f_stat), float(bg.f_pval)

    influence = results.get_influence()
    influence_frame = influence.summary_frame()
    cooks = influence_frame["cooks_d"].to_numpy()
    leverage = influence_frame["hat_diag"].to_numpy()
    std_resid = influence_frame["standard_resid"].to_numpy()
    cooks_threshold = 4.0 / n

    analysis = pd.DataFrame(
        {
            "date": df["date"],
            "dteday": df["dteday"],
            "weathersit": df["weathersit"],
            "cnt": df["cnt"],
            "fitted": fitted,
            "resid": resid,
            "cooks_d": cooks,
            "leverage": leverage,
            "std_resid": std_resid,
        }
    )
    high_influence = analysis.loc[analysis["cooks_d"] > cooks_threshold].sort_values(
        "cooks_d", ascending=False
    )

    # --- small-group tallies ------------------------------------------------
    month_table = pd.crosstab(df["weathersit"], df["mnth"]).reindex(
        index=[1, 2, 3, 4], columns=range(1, 13), fill_value=0
    )
    year_table = pd.crosstab(df["weathersit"], df["yr"]).reindex(
        index=[1, 2, 3, 4], columns=[0, 1], fill_value=0
    )
    weekday_table = pd.crosstab(df["weathersit"], df["weekday"]).reindex(
        index=[1, 2, 3, 4], columns=range(0, 7), fill_value=0
    )

    observed_tables = {
        "month": month_table.loc[[1, 2, 3]],
        "year": year_table.loc[[1, 2, 3]],
        "weekday": weekday_table.loc[[1, 2, 3]],
    }
    zero_cells: dict[str, list[str]] = {}
    thin_cells: dict[str, list[str]] = {}
    for name, table in observed_tables.items():
        zeros = []
        thin = []
        for weathersit in table.index:
            for column in table.columns:
                value = int(table.loc[weathersit, column])
                if name == "month":
                    label = f"weathersit {weathersit}, month {column} ({calendar.month_abbr[column]})"
                elif name == "year":
                    label = f"weathersit {weathersit}, yr {column} ({2011 + column})"
                else:
                    label = f"weathersit {weathersit}, weekday {column} ({WEEKDAY_NAMES[column]}, inferred)"
                if value == 0:
                    zeros.append(label)
                elif value <= 4:
                    thin.append(f"{label}: {value} day(s)")
        zero_cells[name] = zeros
        thin_cells[name] = thin

    # --- residual patterns --------------------------------------------------
    fitted_bins = pd.qcut(analysis["fitted"], 10, duplicates="drop")
    fitted_summary = (
        analysis.groupby(fitted_bins, observed=True)
        .agg(n=("resid", "size"), mean_fitted=("fitted", "mean"), mean_resid=("resid", "mean"))
        .reset_index(drop=True)
    )
    quarter = analysis["date"].dt.to_period("Q").astype(str)
    quarter_summary = (
        analysis.groupby(quarter, observed=True)
        .agg(n=("resid", "size"), mean_resid=("resid", "mean"))
        .reset_index()
        .rename(columns={"date": "quarter"})
    )

    # --- figures ------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.scatter(fitted, resid, s=9, alpha=0.55, edgecolors="none")
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_xlabel("Fitted cnt (rentals/day)")
    ax.set_ylabel("Residual (rentals/day)")
    ax.set_title("Residuals vs fitted — OLS, HAC(7) standard errors")
    fig.tight_layout()
    fig.savefig(FIG_FITTED)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    ax.scatter(analysis["date"], resid, s=9, alpha=0.55, edgecolors="none")
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_xlabel("Date")
    ax.set_ylabel("Residual (rentals/day)")
    ax.set_title("Residuals vs date — OLS, HAC(7) standard errors")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(FIG_DATE)
    plt.close(fig)

    # --- model_summary.txt --------------------------------------------------
    input_sha = sha256_file(DERIVED)
    generated_at = datetime.now(timezone.utc)
    summary_lines = [
        "Step 3 — adjusted OLS with HAC standard errors",
        "",
        f"Generated (UTC): {generated_at.isoformat(timespec='seconds')}",
        "Generated by: src/workflow/03_model.py",
        "Input: data/derived/workflow_daily.csv",
        f"Input SHA-256: {input_sha}",
        "",
        f"Formula: {FORMULA}",
        f"Sample size (n): {n}",
        f"Parameters (k): {k}",
        f"Residual degrees of freedom: {df_resid}",
        "Reference categories: weathersit = 1; mnth = 1; yr = 0; weekday = 0 (Sunday, inferred)",
        f"Standard errors: HAC (Newey-West), Bartlett kernel, maxlags = {MAXLAGS}",
        f"Confidence intervals: {ci_basis}",
        f"Covariance options: {results.cov_kwds.get('description', results.cov_kwds)}",
        "",
        "No model search, variable selection, row removal or recoding was performed.",
        "All conclusions are associations, not causal effects.",
        "",
        "=" * 78,
        "",
        results.summary().as_text(),
        "",
    ]
    SUMMARY_TXT.write_text("\n".join(summary_lines), encoding="utf-8")

    # --- diagnostics.md -----------------------------------------------------
    lines: list[str] = []
    add = lines.append
    add("# Step 3 — diagnostics")
    add("")
    add(f"**Generated (UTC):** {generated_at.isoformat(timespec='seconds')}")
    add("")
    add("**Generated by:** `src/workflow/03_model.py`")
    add("")
    add("**Input:** `data/derived/workflow_daily.csv`")
    add("")
    add(f"**Input SHA-256:** `{input_sha}`")
    add("")
    add("Reported, not acted on. No row was dropped, re-weighted or re-specified")
    add("because of anything below.")
    add("")
    add("## 1. Model and design matrix")
    add("")
    add("| Field | Value |")
    add("|---|---|")
    add(f"| Formula | `{FORMULA}` |")
    add(f"| Sample size (n) | {n} |")
    add(f"| Parameters (k) | {k} |")
    add(f"| Residual df | {df_resid} |")
    add(f"| Design-matrix rank | {rank} |")
    add(f"| Exact collinearity | {'none (rank = k)' if rank == k else 'PRESENT (rank < k)'} |")
    add(f"| Condition number | {cond_number:.2f} |")
    add(f"| Reference category | weathersit = 1 |")
    add(f"| Standard errors | HAC, Bartlett kernel, maxlags = {MAXLAGS} |")
    add(f"| 95% CI basis | {ci_basis} |")
    add("")
    add("The condition number is computed on the design matrix including the")
    add("intercept. It is scale-dependent: a large value means the columns are")
    add("hard to separate numerically, not that the model is wrong.")
    add("")
    add("## 2. Residual summary")
    add("")
    add("| Field | Value |")
    add("|---|---|")
    add(f"| Mean residual | {resid.mean():.6f} |")
    add(f"| SD of residuals | {resid.std(ddof=1):.4f} |")
    add(f"| Minimum residual | {resid.min():.2f} |")
    add(f"| Maximum residual | {resid.max():.2f} |")
    add(f"| Minimum fitted value | {min_fitted:.2f} |")
    add(f"| Negative fitted values | {negative_fitted} of {n} |")
    add("")
    if negative_fitted:
        add("A linear model can produce negative fitted counts; these are reported,")
        add("not clipped. A count model (Poisson / negative binomial) would be a")
        add("different specification and was not fitted.")
        add("")
    add("## 3. Residual patterns")
    add("")
    add("### 3.1 By fitted value (10 quantile bins)")
    add("")
    lines.extend(
        md_table(
            ["Bin", "n", "Mean fitted", "Mean residual"],
            [
                [
                    index + 1,
                    int(row["n"]),
                    f"{row['mean_fitted']:.2f}",
                    f"{row['mean_resid']:.2f}",
                ]
                for index, row in fitted_summary.iterrows()
            ],
        )
    )
    add("")
    add("### 3.2 By calendar quarter")
    add("")
    lines.extend(
        md_table(
            ["Quarter", "n", "Mean residual"],
            [
                [row["quarter"], int(row["n"]), f"{row['mean_resid']:.2f}"]
                for _, row in quarter_summary.iterrows()
            ],
        )
    )
    add("")
    add("Figures: `residuals_vs_fitted.png`, `residuals_vs_date.png`.")
    add("")
    add("## 4. Serial correlation")
    add("")
    add("| Test | Statistic | df | p-value |")
    add("|---|---|---|---|")
    add(f"| Durbin–Watson | {dw:.4f} | — | — |")
    add(f"| Breusch–Godfrey (LM), {MAXLAGS} lags | {bg_lm:.4f} | {MAXLAGS} | {bg_lm_p:.6g} |")
    add("")
    add(f"Breusch–Godfrey F variant: F = {bg_f:.4f}, p = {bg_f_p:.6g}.")
    add("")
    add("Durbin–Watson is near 2 when successive residuals are uncorrelated.")
    add("The HAC standard errors allow for autocorrelation up to the chosen lag")
    add("window; they do not repair a mis-specified mean function.")
    add("")
    add("## 5. Small groups")
    add("")
    add("Category 4 has no days, so it is excluded from the tallies below; its")
    add("empty cells are structural, not a design problem.")
    add("")
    for name, table in observed_tables.items():
        cells = int(table.shape[0] * table.shape[1])
        add(f"- **weathersit × {name}:** {cells} cells among categories 1–3;")
        add(f"  {len(zero_cells[name])} empty, {len(thin_cells[name])} with 1–4 days.")
    add("")
    add("### Empty cells (0 days)")
    add("")
    if any(zero_cells.values()):
        for name in ("month", "year", "weekday"):
            for label in zero_cells[name]:
                add(f"- {label}")
    else:
        add("- none")
    add("")
    add("### Thin cells (1–4 days)")
    add("")
    if any(thin_cells.values()):
        for name in ("month", "year", "weekday"):
            for label in thin_cells[name]:
                add(f"- {label}")
    else:
        add("- none")
    add("")
    add("## 6. Influence and extreme values")
    add("")
    add(f"Cook's D threshold 4/n = {cooks_threshold:.6f}; "
        f"{len(high_influence)} of {n} observations exceed it.")
    add("")
    add("### 6.1 Five largest Cook's D")
    add("")
    lines.extend(
        md_table(
            ["Date", "cnt", "weathersit", "Cook's D", "Leverage", "Std residual"],
            [
                [
                    row["dteday"],
                    int(row["cnt"]),
                    int(row["weathersit"]),
                    f"{row['cooks_d']:.6f}",
                    f"{row['leverage']:.6f}",
                    f"{row['std_resid']:.4f}",
                ]
                for _, row in high_influence.head(5).iterrows()
            ],
        )
    )
    add("")
    add("### 6.2 Five largest `cnt` days")
    add("")
    lines.extend(
        md_table(
            ["Date", "cnt", "weathersit", "Fitted", "Residual", "Cook's D"],
            [
                [
                    row["dteday"],
                    int(row["cnt"]),
                    int(row["weathersit"]),
                    f"{row['fitted']:.2f}",
                    f"{row['resid']:.2f}",
                    f"{row['cooks_d']:.6f}",
                ]
                for _, row in analysis.nlargest(5, "cnt").iterrows()
            ],
        )
    )
    add("")
    add("### 6.3 Five smallest `cnt` days")
    add("")
    lines.extend(
        md_table(
            ["Date", "cnt", "weathersit", "Fitted", "Residual", "Cook's D"],
            [
                [
                    row["dteday"],
                    int(row["cnt"]),
                    int(row["weathersit"]),
                    f"{row['fitted']:.2f}",
                    f"{row['resid']:.2f}",
                    f"{row['cooks_d']:.6f}",
                ]
                for _, row in analysis.nsmallest(5, "cnt").iterrows()
            ],
        )
    )
    add("")
    add("## 7. How to read these diagnostics")
    add("")
    add("- Full rank means no predictor is an exact linear combination of the")
    add("  others; it does not mean the predictors are well separated.")
    add("- A curve in the residual plots would suggest the additive linear mean is")
    add("  incomplete; a fan shape would suggest variance changing with the mean.")
    add("  HAC standard errors address the effect of the latter on uncertainty, not")
    add("  the shape of the mean.")
    add("- Residual autocorrelation affects efficiency; HAC widens or narrows the")
    add("  intervals accordingly, but cannot substitute for a dynamic model.")
    add("- Thin or empty cells mean some adjusted comparisons rest on very few")
    add("  days, and one weekday contributes nothing to the category-3 estimate.")
    add("- Influence measures describe individual days. They are reported only;")
    add("  removing them would be an unapproved exclusion.")
    add("")
    add("## 8. Not done here")
    add("")
    add("- No row removed, trimmed, imputed or re-weighted.")
    add("- No predictor added, dropped or transformed.")
    add("- No reference category changed.")
    add("- No alternative error model (Poisson, negative binomial, log-linear) fitted.")
    add("- No causal interpretation: all estimates are conditional associations.")
    add("")
    add("_Regenerate with `uv run python src/workflow/03_model.py`._")
    add("")
    DIAG.write_text("\n".join(lines), encoding="utf-8")

    # --- console ------------------------------------------------------------
    weather_terms = coef_table[coef_table["is_weather_term"]]
    print()
    print(f"n = {n}; k = {k}; rank = {rank}; df_resid = {df_resid}; condition number = {cond_number:.2f}")
    print(f"reference category: weathersit = 1 (Treatment(reference=1)); CI basis: {ci_basis}")
    print()
    print("Adjusted weather coefficients (rentals/day vs weathersit = 1):")
    print(f"{'term':<48} {'estimate':>12} {'HAC SE':>10} {'95% low':>12} {'95% high':>12}")
    for _, row in weather_terms.iterrows():
        print(
            f"{row['term']:<48} {row['estimate']:>12,.2f} {row['std_err_hac']:>10,.2f} "
            f"{row['ci_95_low']:>12,.2f} {row['ci_95_high']:>12,.2f}"
        )
    print()
    print(f"Durbin-Watson = {dw:.4f}; Breusch-Godfrey LM({MAXLAGS}) = {bg_lm:.4f}, p = {bg_lm_p:.6g}")
    print(f"negative fitted values = {negative_fitted}; minimum fitted = {min_fitted:.2f}")
    print(f"Cook's D > 4/n: {len(high_influence)} observations")

    manifest_path, manifest_rows, manifest_sha = _manifest.update_manifest()
    print()
    print(f"wrote {COEF.relative_to(ROOT).as_posix()} ({len(coef_table)} terms)")
    print(f"wrote {SUMMARY_TXT.relative_to(ROOT).as_posix()}")
    print(f"wrote {DIAG.relative_to(ROOT).as_posix()}")
    print(f"wrote {FIG_FITTED.relative_to(ROOT).as_posix()}")
    print(f"wrote {FIG_DATE.relative_to(ROOT).as_posix()}")
    print(
        f"updated {manifest_path.relative_to(ROOT).as_posix()} "
        f"({manifest_rows} outputs listed, sha256={manifest_sha})"
    )
    print("status: PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
