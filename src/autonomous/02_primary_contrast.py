"""Step 02 - crude weather contrast in `cnt`.

Reports counts and means for every weather category, with category 4 reported
as n = 0 and an undefined mean. The only contrast is mean(3) - mean(1),
reported as a point estimate with no confidence interval (pre-agreed decision).

Writes: results/autonomous/primary_contrast.csv, primary_contrast.md,
        results/autonomous/checks_contrast.csv
"""

from __future__ import annotations

import sys

import pandas as pd

import _common as c

CATS = [1, 2, 3, 4]


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    d = pd.read_csv(c.RAW, parse_dates=["dteday"])
    rows_in = len(d)

    # ---- integrity checks that involve the outcome ------------------------
    diff = (d["cnt"] - (d["casual"] + d["registered"])).abs().max()
    neg = int((d[["casual", "registered", "cnt"]] < 0).sum().sum())
    used = d[d["weathersit"].isin(CATS) & d["cnt"].notna()]
    rows_used = len(used)
    checks = pd.DataFrame([
        {"check": "cnt = casual + registered, max abs difference", "value": int(diff),
         "expected": "0", "status": "PASS" if diff == 0 else "FAIL"},
        {"check": "negative count values", "value": neg, "expected": "0",
         "status": "PASS" if neg == 0 else "FAIL"},
        {"check": "rows read", "value": rows_in, "expected": "731",
         "status": "PASS" if rows_in == 731 else "FAIL"},
        {"check": "rows used", "value": rows_used, "expected": str(rows_in),
         "status": "PASS" if rows_used == rows_in else "FAIL"},
        {"check": "rows dropped", "value": rows_in - rows_used, "expected": "0",
         "status": "PASS" if rows_used == rows_in else "FAIL"},
    ])
    c.write_df(checks, "checks_contrast.csv", overwrite)
    if (checks["status"] == "FAIL").any():
        raise SystemExit("Outcome integrity checks failed; stopping for a documented decision.")

    # ---- descriptive statistics per category ------------------------------
    out = []
    for cat in CATS:
        x = used.loc[used["weathersit"] == cat, "cnt"]
        n = len(x)
        if n == 0:
            out.append({"weathersit": cat, "n": 0, "mean_cnt": None, "sd_cnt": None,
                        "se_mean_cnt": None, "median_cnt": None, "min_cnt": None,
                        "max_cnt": None, "sum_cnt": 0,
                        "note": "no observed days; mean undefined (not zero)"})
        else:
            out.append({
                "weathersit": cat, "n": n, "mean_cnt": float(x.mean()),
                "sd_cnt": float(x.std(ddof=1)) if n > 1 else None,
                "se_mean_cnt": float(x.std(ddof=1) / n ** 0.5) if n > 1 else None,
                "median_cnt": float(x.median()), "min_cnt": int(x.min()),
                "max_cnt": int(x.max()), "sum_cnt": int(x.sum()), "note": "",
            })
    pc = pd.DataFrame(out)

    mean1 = float(used.loc[used["weathersit"] == 1, "cnt"].mean())
    mean3 = float(used.loc[used["weathersit"] == 3, "cnt"].mean())
    gap = mean3 - mean1
    gap_row = pd.DataFrame([{
        "weathersit": "3 minus 1", "n": None, "mean_cnt": gap, "sd_cnt": None,
        "se_mean_cnt": None, "median_cnt": None, "min_cnt": None, "max_cnt": None,
        "sum_cnt": None,
        "note": "crude difference, rentals per day; point estimate only, no confidence interval (pre-agreed)",
    }])
    pc_out = pd.concat([pc, gap_row], ignore_index=True)
    c.write_df(pc_out, "primary_contrast.csv", overwrite)

    # ---- markdown ---------------------------------------------------------
    def cell(v, nd=3):
        return "-" if v is None else c.fmt(v, nd)

    L = []
    L.append("# Primary result - crude contrast in daily rentals")
    L.append("")
    L.append(f"Produced by `src/autonomous/02_primary_contrast.py` at {c.utcnow()}.")
    L.append("")
    L.append("Outcome: `cnt`, total daily rentals (one row = one calendar day).")
    L.append("Unit of the contrast: rentals per day.")
    L.append("")
    L.append("## Row ledger")
    L.append("")
    L.append(f"- Rows read: {rows_in}")
    L.append(f"- Rows used: {rows_used}")
    L.append(f"- Rows dropped: {rows_in - rows_used} (no filter, merge or exclusion applied)")
    L.append("")
    L.append("## Counts and means by weather category (unadjusted)")
    L.append("")
    L.append("| weathersit | Days (n) | Mean cnt | SD | SE of mean | Median | Min | Max |")
    L.append("|---|---|---|---|---|---|---|---|")
    for r in pc.itertuples():
        L.append(f"| {r.weathersit} | {r.n} | {cell(r.mean_cnt)} | {cell(r.sd_cnt)} | "
                 f"{cell(r.se_mean_cnt)} | {cell(r.median_cnt, 0)} | {cell(r.min_cnt, 0)} | "
                 f"{cell(r.max_cnt, 0)} |")
    L.append("")
    L.append("Category 4 has n = 0 observed days. Its mean is **undefined**, not zero, and")
    L.append("no category-4 row is pooled, estimated or omitted from the table.")
    L.append("")
    L.append("## Contrast of interest")
    L.append("")
    L.append("```")
    L.append("mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1)")
    L.append(f"= {mean3:,.6f} - {mean1:,.6f}")
    L.append(f"= {gap:,.6f} rentals per day")
    L.append("```")
    L.append("")
    L.append("Point estimate only. As pre-agreed, no confidence interval is reported for")
    L.append("the crude difference, and no other contrast is computed or selected.")
    L.append("")
    L.append("Pre-stated prediction (plan.md section 2): category 3 has fewer rentals than")
    L.append(f"category 1. The observed crude difference is {gap:,.3f}, i.e. "
             f"{'non-negative' if gap >= 0 else 'negative'}; "
             f"{'this contradicts the directional prediction' if gap >= 0 else 'this is consistent with the directional prediction'}.")
    L.append("")
    L.append("This is an unadjusted comparison. Category 3 is concentrated in late 2011")
    L.append("cold months (see `design_checks.md`), so the crude gap mixes weather with")
    L.append("season, year and calendar composition; it is not an adjusted association.")
    L.append("")
    L.append("## Integrity checks")
    L.append("")
    L.append("| Check | Value | Expected | Status |")
    L.append("|---|---|---|---|")
    for r in checks.itertuples():
        L.append(f"| {r.check} | {r.value} | {r.expected} | {r.status} |")
    L.append("")
    L.append("`cnt = casual + registered` holds exactly, so no outcome construction step")
    L.append("was needed. Source: `results/autonomous/checks_contrast.csv`.")
    L.append("")
    L.append("All numbers in this file: `results/autonomous/primary_contrast.csv`.")
    L.append("")

    c.write_text("primary_contrast.md", "\n".join(L) + "\n", overwrite)

    print(f"rows_in={rows_in} rows_used={rows_used} dropped={rows_in - rows_used}")
    print(f"n_by_cat={dict(zip(pc['weathersit'], pc['n']))}")
    print(f"mean1={mean1:.6f} mean3={mean3:.6f} gap={gap:.6f}")


if __name__ == "__main__":
    main()
