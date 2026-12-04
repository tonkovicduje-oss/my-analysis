#!/usr/bin/env python
"""Step 2 of the supervised workflow: describe `cnt` by weather category.

Reads ``data/derived/workflow_daily.csv`` (never the raw file) and writes:

    results/workflow/weather_summary.csv
    results/workflow/headline.csv

Reports unadjusted counts, means, sample standard deviations and medians for
every documented weather category, including category 4 with n = 0 and an
undefined mean. The headline file carries the fixed contrast
mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1) as a point estimate only.

No model, test or confidence interval is produced here.

Run from the repository root:

    uv run python src/workflow/02_describe.py

Related choices: C-004, C-005, C-006, C-018.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

import _manifest

ROOT = Path(__file__).resolve().parents[2]
DERIVED = ROOT / "data" / "derived" / "workflow_daily.csv"
SUMMARY = ROOT / "results" / "workflow" / "weather_summary.csv"
HEADLINE = ROOT / "results" / "workflow" / "headline.csv"

EXPECTED_ROWS = 731
EXPECTED_COLUMNS = 16
CATEGORIES = (1, 2, 3, 4)


class ValidationError(RuntimeError):
    """Raised when the derived input does not meet the agreed conditions."""


def check(name: str, expected: object, observed: object, ok: bool) -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {observed}")
    if not ok:
        raise ValidationError(f"{name} — expected {expected}, observed {observed}")


def fmt(value: float | None) -> str:
    return "undefined" if value is None else f"{value:,.2f}"


def run() -> None:
    if not DERIVED.is_file():
        raise ValidationError(
            f"derived input missing: {DERIVED.relative_to(ROOT).as_posix()}; run step 1 first"
        )

    df = pd.read_csv(DERIVED)
    rows, columns = df.shape
    check("Derived row count", EXPECTED_ROWS, rows, rows == EXPECTED_ROWS)
    check("Derived column count", EXPECTED_COLUMNS, columns, columns == EXPECTED_COLUMNS)
    check(
        "Required columns present",
        "weathersit, cnt",
        "present" if {"weathersit", "cnt"} <= set(df.columns) else "missing",
        {"weathersit", "cnt"} <= set(df.columns),
    )

    missing = int(df[["weathersit", "cnt"]].isna().sum().sum())
    check("Missing weathersit/cnt cells", 0, missing, missing == 0)

    bad_codes = int((~df["weathersit"].isin(CATEGORIES)).sum())
    check("weathersit codes within 1..4", 0, bad_codes, bad_codes == 0)

    counts = df["weathersit"].value_counts().reindex(CATEGORIES, fill_value=0)
    total_days = int(counts.sum())
    check("Category counts sum to rows", rows, total_days, total_days == rows)
    check("Category 4 observed days", 0, int(counts.loc[4]), int(counts.loc[4]) == 0)

    summary_rows: list[dict[str, object]] = []
    stats: dict[int, dict[str, float | None]] = {}
    for code in CATEGORIES:
        group = df.loc[df["weathersit"] == code, "cnt"]
        n = int(len(group))
        mean = float(group.mean()) if n else None
        sd = float(group.std(ddof=1)) if n >= 2 else None
        median = float(group.median()) if n else None
        stats[code] = {"n": n, "mean": mean, "sd": sd, "median": median}
        if n == 0:
            note = "no observed days; mean, SD and median undefined (not zero)"
            status = "undefined"
        else:
            note = "unadjusted; sample SD (ddof=1)"
            status = "observed"
        summary_rows.append(
            {
                "weathersit": code,
                "n": n,
                "mean_cnt": mean,
                "sd_cnt": sd,
                "median_cnt": median,
                "status": status,
                "note": note,
            }
        )

    summary = pd.DataFrame(
        summary_rows,
        columns=["weathersit", "n", "mean_cnt", "sd_cnt", "median_cnt", "status", "note"],
    )

    mean_1 = stats[1]["mean"]
    mean_3 = stats[3]["mean"]
    if mean_1 is None or mean_3 is None:
        raise ValidationError("category 1 or 3 has no observed days; the fixed contrast is undefined")
    difference = mean_3 - mean_1

    headline_rows = [
        {
            "metric": "diff_weathersit_3_minus_1",
            "label": "mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1)",
            "value": difference,
            "unit": "rentals/day",
            "note": "unadjusted association; point estimate only; no CI or test (C-006)",
        },
        {
            "metric": "mean_cnt_weathersit_1",
            "label": "mean(cnt | weathersit = 1)",
            "value": mean_1,
            "unit": "rentals/day",
            "note": "unadjusted crude mean; all observed category-1 days",
        },
        {
            "metric": "mean_cnt_weathersit_3",
            "label": "mean(cnt | weathersit = 3)",
            "value": mean_3,
            "unit": "rentals/day",
            "note": "unadjusted crude mean; all observed category-3 days",
        },
        {
            "metric": "n_weathersit_1",
            "label": "n days, weathersit = 1",
            "value": stats[1]["n"],
            "unit": "days",
            "note": "days contributing to the category-1 mean",
        },
        {
            "metric": "n_weathersit_3",
            "label": "n days, weathersit = 3",
            "value": stats[3]["n"],
            "unit": "days",
            "note": "days contributing to the category-3 mean",
        },
    ]
    # The value column mixes rental counts and day counts, so it is built as an
    # object Series: pandas would otherwise coerce 463 and 21 to 463.0 and 21.0.
    headline = pd.DataFrame(
        {
            "metric": [row["metric"] for row in headline_rows],
            "label": [row["label"] for row in headline_rows],
            "value": pd.Series([row["value"] for row in headline_rows], dtype="object"),
            "unit": [row["unit"] for row in headline_rows],
            "note": [row["note"] for row in headline_rows],
        }
    )

    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(SUMMARY, index=False, encoding="utf-8", lineterminator="\n")
    headline.to_csv(HEADLINE, index=False, encoding="utf-8", lineterminator="\n")

    print()
    print("Unadjusted summary of cnt by weathersit (rentals/day):")
    print(f"{'weathersit':>10}  {'n':>5}  {'mean':>10}  {'sd':>10}  {'median':>10}  status")
    for code in CATEGORIES:
        item = stats[code]
        print(
            f"{code:>10}  {item['n']:>5}  {fmt(item['mean']):>10}  "
            f"{fmt(item['sd']):>10}  {fmt(item['median']):>10}  "
            f"{'undefined' if item['n'] == 0 else 'observed'}"
        )

    print()
    print("Headline (unadjusted, point estimate only):")
    print("  mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1)")
    print(f"  = {mean_3:,.6f} - {mean_1:,.6f}")
    print(f"  = {difference:,.6f} rentals/day")
    if difference < 0:
        sign = "negative"
    elif difference > 0:
        sign = "positive"
    else:
        sign = "zero"
    print(f"  observed sign: {sign} (pre-stated prediction: category 3 < category 1)")

    manifest_path, manifest_rows, manifest_sha = _manifest.update_manifest()
    print()
    print(f"wrote {SUMMARY.relative_to(ROOT).as_posix()} (4 rows)")
    print(f"wrote {HEADLINE.relative_to(ROOT).as_posix()} (5 rows)")
    print(
        f"updated {manifest_path.relative_to(ROOT).as_posix()} "
        f"({manifest_rows} outputs listed, sha256={manifest_sha})"
    )
    print("status: PASSED")


def main() -> int:
    try:
        run()
    except ValidationError as exc:
        print(f"[STOP] {exc}", file=sys.stderr)
        print("No output was published for this step.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
