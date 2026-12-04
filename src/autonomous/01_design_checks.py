"""Step 01 - design checks (outcome-blind).

Checks the schema, encodings, category counts, cross-tabulation thin cells and
the rank / condition number of the exact design matrix. `cnt` values are never
summarised here, and `casual` / `registered` are not touched.

Writes under results/autonomous/:
  checks.csv, weathersit_counts.csv, weathersit_crosstabs.csv, thin_cells.csv,
  holiday_weekday.csv, design_matrix_summary.csv, design_checks.md
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd
import patsy

import _common as c

CATS = [1, 2, 3, 4]
OTHER_VARS = {"mnth": range(1, 13), "yr": [0, 1], "weekday": range(0, 7)}
WEEKDAY_LABELS = {0: "Sunday", 1: "Monday", 2: "Tuesday", 3: "Wednesday",
                  4: "Thursday", 5: "Friday", 6: "Saturday"}


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    d = pd.read_csv(c.RAW, parse_dates=["dteday"])

    # ---- schema -----------------------------------------------------------
    checks = []

    def check(name, value, expected, ok):
        checks.append({"check": name, "value": value, "expected": expected,
                       "status": "PASS" if ok else "FAIL"})

    check("row count", len(d), "731", len(d) == 731)
    check("column count", d.shape[1], "16", d.shape[1] == 16)
    check("columns as expected", "|".join(d.columns), "|".join(c.EXPECTED_COLUMNS),
          list(d.columns) == c.EXPECTED_COLUMNS)
    check("duplicate dates", int(d["dteday"].duplicated().sum()), "0",
          d["dteday"].duplicated().sum() == 0)
    check("missing cells", int(d.isna().sum().sum()), "0", d.isna().sum().sum() == 0)
    check("dates strictly increasing", bool(d["dteday"].is_monotonic_increasing),
          "True", bool(d["dteday"].is_monotonic_increasing))
    check("date range", f"{d['dteday'].min():%Y-%m-%d} to {d['dteday'].max():%Y-%m-%d}",
          "2011-01-01 to 2012-12-31",
          str(d["dteday"].min().date()) == "2011-01-01" and str(d["dteday"].max().date()) == "2012-12-31")

    for col in ["yr", "mnth", "holiday", "weekday", "workingday", "weathersit", "cnt"]:
        check(f"{col} dtype integer", str(d[col].dtype), "integer", pd.api.types.is_integer_dtype(d[col]))

    def int_list(series):
        return str(sorted(int(v) for v in series.unique()))

    check("yr values", int_list(d["yr"]), "[0, 1]", set(d["yr"].unique()) == {0, 1})
    check("mnth range", f"{d['mnth'].min()}-{d['mnth'].max()}", "1-12",
          d["mnth"].min() == 1 and d["mnth"].max() == 12)
    check("holiday values", int_list(d["holiday"]), "[0, 1]",
          set(d["holiday"].unique()) == {0, 1})
    check("weekday range", f"{d['weekday'].min()}-{d['weekday'].max()}", "0-6",
          d["weekday"].min() == 0 and d["weekday"].max() == 6)
    check("workingday values", int_list(d["workingday"]), "[0, 1]",
          set(d["workingday"].unique()) == {0, 1})
    check("weathersit values observed", int_list(d["weathersit"]), "1, 2, 3",
          set(d["weathersit"].unique()) == {1, 2, 3})

    for col in ["temp", "atemp", "hum", "windspeed"]:
        check(f"{col} non-negative", f"min={d[col].min():.8f}", ">= 0", bool(d[col].min() >= 0))
        check(f"{col} within 0-1", f"min={d[col].min():.8f}, max={d[col].max():.8f}",
              "0 <= x <= 1", bool(d[col].min() >= 0 and d[col].max() <= 1))

    # ---- weather category counts (no outcome) -----------------------------
    counts = d["weathersit"].value_counts().reindex(CATS, fill_value=0)
    wc = pd.DataFrame({
        "weathersit": CATS,
        "days": [int(counts[k]) for k in CATS],
        "share_of_731": [counts[k] / len(d) for k in CATS],
        "observed": ["yes" if counts[k] > 0 else "no" for k in CATS],
    })
    c.write_df(wc, "weathersit_counts.csv", overwrite)

    # ---- cross-tabulations ------------------------------------------------
    rows = []
    for var, levels in OTHER_VARS.items():
        tab = pd.crosstab(d["weathersit"], d[var]).reindex(index=CATS, columns=list(levels), fill_value=0)
        for cat in CATS:
            for lev in levels:
                rows.append({"table": f"weathersit x {var}", "weathersit": cat,
                             "other_variable": var, "level": lev, "days": int(tab.loc[cat, lev])})
    ct = pd.DataFrame(rows)
    c.write_df(ct, "weathersit_crosstabs.csv", overwrite)

    # Thin cells counted over observed categories only; category 4 contributes
    # an entirely empty row by construction, reported separately.
    thin_rows = []
    for var in OTHER_VARS:
        sub = ct[(ct["other_variable"] == var) & (ct["weathersit"].isin([1, 2, 3]))]
        zero = sub[sub["days"] == 0]
        one_to_four = sub[(sub["days"] >= 1) & (sub["days"] <= 4)]
        thin_rows.append({
            "table": f"weathersit x {var}",
            "cells_checked": len(sub),
            "cells_zero": len(zero),
            "cells_1_to_4": len(one_to_four),
            "zero_detail": "; ".join(
                f"weathersit={r.weathersit}, {var}={r.level}" for r in zero.itertuples()),
            "thin_detail": "; ".join(
                f"weathersit={r.weathersit}, {var}={r.level} (n={r.days})" for r in one_to_four.itertuples()),
        })
    thin = pd.DataFrame(thin_rows)
    c.write_df(thin, "thin_cells.csv", overwrite)

    # ---- weekday encoding (inferred, documented as inference) -------------
    inferred = (d["dteday"].dt.dayofweek + 1) % 7
    wd_mismatch = int((inferred != d["weekday"]).sum())
    check("weekday matches 0=Sunday..6=Saturday inference", wd_mismatch, "0 mismatches",
          wd_mismatch == 0)

    # ---- holiday distribution (design note, no outcome) -------------------
    hol = (d.groupby("weekday")["holiday"].sum().reindex(range(7), fill_value=0)
           .astype(int).reset_index().rename(columns={"holiday": "holiday_days"}))
    hol["weekday_label_inferred"] = hol["weekday"].map(WEEKDAY_LABELS)
    hol["all_days"] = d.groupby("weekday").size().reindex(range(7), fill_value=0).astype(int).values
    c.write_df(hol, "holiday_weekday.csv", overwrite)
    check("holiday days total", int(d["holiday"].sum()), "21", int(d["holiday"].sum()) == 21)
    non_monday_holidays = int(hol.loc[hol["weekday"] != 1, "holiday_days"].sum())
    check("non-Monday holiday days", non_monday_holidays, "6", non_monday_holidays == 6)

    # category 3 by year (design note)
    cat3_by_year = d[d["weathersit"] == 3]["yr"].value_counts().reindex([0, 1], fill_value=0)
    check("category 3 days in 2011 (yr=0)", int(cat3_by_year[0]), "15", int(cat3_by_year[0]) == 15)
    check("category 3 days in 2012 (yr=1)", int(cat3_by_year[1]), "6", int(cat3_by_year[1]) == 6)

    # ---- design matrix rank and condition ---------------------------------
    X = patsy.dmatrix(c.RHS, d, return_type="dataframe")
    vals = np.asarray(X, dtype=float)
    rank = int(np.linalg.matrix_rank(vals))
    ncol = vals.shape[1]
    cond = float(np.linalg.cond(vals))
    check("design matrix columns", ncol, "25", ncol == 25)
    check("design matrix rank equals columns", rank, str(ncol), rank == ncol)

    dms = pd.DataFrame([
        {"property": "rows", "value": vals.shape[0]},
        {"property": "columns_including_intercept", "value": ncol},
        {"property": "matrix_rank", "value": rank},
        {"property": "exact_collinearity", "value": "no" if rank == ncol else "yes"},
        {"property": "condition_number_2norm", "value": f"{cond:.6f}"},
        {"property": "smallest_singular_value", "value": f"{np.linalg.svd(vals, compute_uv=False).min():.6e}"},
        {"property": "largest_singular_value", "value": f"{np.linalg.svd(vals, compute_uv=False).max():.6f}"},
    ])
    c.write_df(dms, "design_matrix_summary.csv", overwrite)

    checks_df = pd.DataFrame(checks)
    c.write_df(checks_df, "checks.csv", overwrite)

    # ---- markdown ---------------------------------------------------------
    failed = checks_df[checks_df["status"] == "FAIL"]
    L = []
    L.append("# Design checks - autonomous run (outcome-blind)")
    L.append("")
    L.append(f"Produced by `src/autonomous/01_design_checks.py` at {c.utcnow()}.")
    L.append("`cnt`, `casual` and `registered` values are not summarised in this step.")
    L.append("")
    L.append("## 1. Schema and value checks")
    L.append("")
    L.append(f"{len(checks_df)} checks run; {len(failed)} failed.")
    L.append("")
    L.append("| Check | Value | Expected | Status |")
    L.append("|---|---|---|---|")
    for r in checks_df.itertuples():
        L.append(f"| {r.check} | {r.value} | {r.expected} | {r.status} |")
    L.append("")
    L.append("Machine-readable: `results/autonomous/checks.csv`.")
    L.append("")
    L.append("## 2. Weather category counts")
    L.append("")
    L.append("| weathersit | Days | Share of 731 | Observed |")
    L.append("|---|---|---|---|")
    for r in wc.itertuples():
        L.append(f"| {r.weathersit} | {r.days} | {r.share_of_731:.4f} | {r.observed} |")
    L.append("")
    L.append("Category 4 has zero observed days; no mean or contrast involving it can")
    L.append("be estimated. It is retained in every table as `n = 0`, not as zero rentals.")
    L.append("")
    L.append("Source: `results/autonomous/weathersit_counts.csv`.")
    L.append("")
    L.append("## 3. Cross-tabulation thin cells")
    L.append("")
    L.append("Thin cells are counted over the three observed categories (1-3). The")
    L.append("category-4 row is empty by construction in every table (0 days in all")
    L.append("12 + 2 + 7 = 21 cells) and is not counted again here.")
    L.append("")
    L.append("| Table | Cells checked | n = 0 | 1 <= n <= 4 | Empty cells | Thin cells |")
    L.append("|---|---|---|---|---|---|")
    for r in thin.itertuples():
        L.append(f"| {r.table} | {r.cells_checked} | {r.cells_zero} | {r.cells_1_to_4} | "
                 f"{r.zero_detail or '-'} | {r.thin_detail or '-'} |")
    L.append("")
    L.append("Source: `results/autonomous/thin_cells.csv`, `weathersit_crosstabs.csv`.")
    L.append("")
    L.append("## 4. Weekday encoding - inferred, not documented")
    L.append("")
    L.append(f"`(pandas dayofweek + 1) mod 7` reproduces the `weekday` column with "
             f"{wd_mismatch} mismatches across {len(d)} days, consistent with")
    L.append("0 = Sunday ... 6 = Saturday. This mapping is **inferred from the data**, not")
    L.append("documented in `Readme.txt`; any day names below carry that caveat.")
    L.append("")
    L.append("## 5. Holiday distribution (design note)")
    L.append("")
    L.append("| weekday | Inferred label | Holiday days | All days |")
    L.append("|---|---|---|---|")
    for r in hol.itertuples():
        L.append(f"| {r.weekday} | {r.weekday_label_inferred} | {r.holiday_days} | {r.all_days} |")
    L.append("")
    L.append(f"{int(d['holiday'].sum())} holiday days, all on weekdays, "
             f"{int(hol.loc[hol['weekday'] == 1, 'holiday_days'].iloc[0])} on Mondays "
             f"(inferred label); with `C(weekday)` in the model only "
             f"{non_monday_holidays} non-Monday holidays inform the holiday term.")
    L.append("")
    L.append("Source: `results/autonomous/holiday_weekday.csv`.")
    L.append("")
    L.append("Category 3 days by year (for later interpretation): "
             f"2011 = {int(cat3_by_year[0])}, 2012 = {int(cat3_by_year[1])}.")
    L.append("")
    L.append("## 6. Design matrix rank and condition")
    L.append("")
    L.append("| Property | Value |")
    L.append("|---|---|")
    for r in dms.itertuples():
        L.append(f"| {r.property} | {r.value} |")
    L.append("")
    L.append("Rank equals the number of columns, so there is no exact collinearity.")
    L.append("The condition number is computed on the 2-norm of the design matrix with")
    L.append("normalized weather covariates and 0/1 dummies; it is scale-dependent and is")
    L.append("reported as a diagnostic, not as a pass/fail threshold.")
    L.append("")
    L.append("Source: `results/autonomous/design_matrix_summary.csv`.")
    L.append("")
    L.append("## 7. Row ledger")
    L.append("")
    L.append(f"Rows read: {len(d)}. Rows used: {len(d)}. Rows dropped: 0. No filter,")
    L.append("merge or exclusion is applied in this step.")
    L.append("")

    c.write_text("design_checks.md", "\n".join(L) + "\n", overwrite)

    print(f"checks={len(checks_df)} failed={len(failed)} "
          f"weathersit_counts={dict(zip(wc['weathersit'], wc['days']))} "
          f"rank={rank}/{ncol} cond={cond:.3f}")
    if len(failed):
        raise SystemExit("Design checks failed; see results/autonomous/design_checks.md")


if __name__ == "__main__":
    main()
