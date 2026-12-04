#!/usr/bin/env python
"""Step 4 of the supervised workflow: descriptive figures and the manifest.

Reads the saved outputs of steps 1-3 (never the raw file for numbers) and writes:

    results/workflow/weather_means.png
    results/workflow/daily_rentals.png

then refreshes ``results/workflow/manifest.csv`` so it lists every workflow
output that exists, and re-verifies the raw-file SHA-256.

No estimation happens here: the bar heights come from ``weather_summary.csv``
and the time series from ``workflow_daily.csv``.

Run from the repository root:

    uv run python src/workflow/04_plot.py

Related choices: C-011, C-013.
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import StrMethodFormatter

import _manifest

ROOT = Path(__file__).resolve().parents[2]
DERIVED = ROOT / "data" / "derived" / "workflow_daily.csv"
SUMMARY = ROOT / "results" / "workflow" / "weather_summary.csv"
HEADLINE = ROOT / "results" / "workflow" / "headline.csv"
RAW = ROOT / "data" / "raw" / "day.csv"
HASH_RECORD = ROOT / "results" / "raw_file_hash.txt"
FIG_MEANS = ROOT / "results" / "workflow" / "weather_means.png"
FIG_SERIES = ROOT / "results" / "workflow" / "daily_rentals.png"

EXPECTED_ROWS = 731
CATEGORIES = (1, 2, 3, 4)
BAR_COLORS = {1: "#4C72B0", 2: "#DD8452", 3: "#55A868"}


class ValidationError(RuntimeError):
    """Raised when a saved output is missing or inconsistent."""


def check(name: str, expected: object, observed: object, ok: bool) -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {observed}")
    if not ok:
        raise ValidationError(f"{name} — expected {expected}, observed {observed}")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pinned_sha(path: Path) -> str:
    match = re.search(
        r"^\s*sha256\s*:\s*([0-9a-fA-F]{64})\s*$", path.read_text(encoding="utf-8"), re.MULTILINE
    )
    if match is None:
        raise ValidationError(f"no SHA-256 found in {path}")
    return match.group(1).lower()


def run() -> int:
    for path in (DERIVED, SUMMARY, HEADLINE, RAW, HASH_RECORD):
        check(
            f"Input present: {path.relative_to(ROOT).as_posix()}",
            "exists",
            "exists" if path.is_file() else "missing",
            path.is_file(),
        )

    # --- saved summaries ----------------------------------------------------
    summary = pd.read_csv(SUMMARY).set_index("weathersit")
    check("Summary categories", list(CATEGORIES), list(summary.index), list(summary.index) == list(CATEGORIES))
    check("Summary rows", 4, len(summary), len(summary) == 4)

    days_total = int(summary["n"].sum())
    check("Summary day counts sum", EXPECTED_ROWS, days_total, days_total == EXPECTED_ROWS)
    check("Category 4 days", 0, int(summary.loc[4, "n"]), int(summary.loc[4, "n"]) == 0)
    check(
        "Category 4 mean undefined",
        "undefined",
        "undefined" if pd.isna(summary.loc[4, "mean_cnt"]) else summary.loc[4, "mean_cnt"],
        pd.isna(summary.loc[4, "mean_cnt"]),
    )

    means: dict[int, float] = {}
    for code in (1, 2, 3):
        value = summary.loc[code, "mean_cnt"]
        check(f"Category {code} mean present", "number", value, pd.notna(value))
        means[code] = float(value)

    headline = pd.read_csv(HEADLINE)
    difference_row = headline.loc[headline["metric"] == "diff_weathersit_3_minus_1"]
    check("Headline difference row present", 1, len(difference_row), len(difference_row) == 1)
    label = str(difference_row.iloc[0]["label"])
    check(
        "Headline label names both categories",
        "weathersit = 3 and weathersit = 1",
        label,
        "weathersit = 3" in label and "weathersit = 1" in label,
    )
    label_value = float(difference_row.iloc[0]["value"])
    check(
        "Headline value equals mean 3 minus mean 1",
        f"{means[3] - means[1]:.10f}",
        f"{label_value:.10f}",
        abs(label_value - (means[3] - means[1])) < 1e-9,
    )

    # --- daily series -------------------------------------------------------
    df = pd.read_csv(DERIVED)
    df["date"] = pd.to_datetime(df["dteday"], format="%Y-%m-%d", errors="coerce")
    check("Derived rows", EXPECTED_ROWS, len(df), len(df) == EXPECTED_ROWS)
    check("Derived dates parse", 0, int(df["date"].isna().sum()), int(df["date"].isna().sum()) == 0)
    check(
        "Derived dates sorted",
        "ascending",
        "ascending" if df["date"].is_monotonic_increasing else "not ascending",
        df["date"].is_monotonic_increasing,
    )
    category3_days = int((df["weathersit"] == 3).sum())
    check("Category-3 days in series", int(summary.loc[3, "n"]), category3_days, category3_days == int(summary.loc[3, "n"]))

    # --- raw-file integrity, before writing figures ------------------------
    expected_sha = pinned_sha(HASH_RECORD)
    observed_sha = sha256_file(RAW)
    check("Raw-file SHA-256 matches pinned record", expected_sha, observed_sha, observed_sha == expected_sha)

    # --- figure 1: unadjusted means with counts ----------------------------
    fig, ax = plt.subplots(figsize=(7.8, 4.9), dpi=150)
    positions = [1, 2, 3]
    heights = [means[code] for code in positions]
    ax.bar(
        positions,
        heights,
        width=0.62,
        color=[BAR_COLORS[code] for code in positions],
        edgecolor="black",
        linewidth=0.5,
        zorder=2,
    )
    for code in positions:
        ax.text(
            code,
            means[code] + 90,
            f"n = {int(summary.loc[code, 'n'])}\nmean = {means[code]:,.0f}",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    ax.text(
        4,
        90,
        "n = 0\nmean undefined",
        ha="center",
        va="bottom",
        fontsize=9,
        color="dimgray",
    )
    ax.set_xticks(list(CATEGORIES))
    ax.set_xticklabels([str(code) for code in CATEGORIES])
    ax.set_xlim(0.4, 4.6)
    ax.set_ylim(0, max(heights) * 1.22)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("weathersit category code")
    ax.set_ylabel("Mean daily rentals (cnt), rentals/day")
    ax.set_title("Unadjusted mean daily rentals by weather category")
    ax.grid(axis="y", color="0.9", linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    fig.text(
        0.5,
        0.01,
        "Crude means, no adjustment. Bars start at zero. Category 4 has no observed days.",
        ha="center",
        fontsize=7.5,
        color="dimgray",
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    FIG_MEANS.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_MEANS)
    plt.close(fig)

    # --- figure 2: daily series with category-3 days -----------------------
    fig, ax = plt.subplots(figsize=(9.2, 4.9), dpi=150)
    ax.plot(
        df["date"],
        df["cnt"],
        color="#4C72B0",
        linewidth=0.7,
        label="Daily total (cnt)",
        zorder=1,
    )
    mask = df["weathersit"] == 3
    ax.scatter(
        df.loc[mask, "date"],
        df.loc[mask, "cnt"],
        s=20,
        color="#C44E52",
        edgecolor="black",
        linewidth=0.3,
        zorder=3,
        label=f"weathersit = 3 (n = {category3_days})",
    )
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily rentals (cnt), rentals/day")
    ax.set_title("Daily rentals over time, 2011-01-01 to 2012-12-31")
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.grid(axis="y", color="0.9", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    fig.text(
        0.5,
        0.01,
        "Line: every calendar day. Markers: the 21 category-3 days. No smoothing.",
        ha="center",
        fontsize=7.5,
        color="dimgray",
    )
    fig.autofmt_xdate()
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(FIG_SERIES)
    plt.close(fig)

    for figure in (FIG_MEANS, FIG_SERIES):
        check(
            f"Figure written: {figure.name}",
            "non-empty PNG",
            f"{figure.stat().st_size:,} bytes",
            figure.is_file() and figure.stat().st_size > 0,
        )

    # --- manifest and final integrity check --------------------------------
    manifest_path, manifest_rows, manifest_sha = _manifest.update_manifest()
    check(
        "Manifest lists all workflow outputs",
        11,
        manifest_rows,
        manifest_rows == 11,
    )

    final_sha = sha256_file(RAW)
    check("Raw-file SHA-256 after run", expected_sha, final_sha, final_sha == expected_sha)

    print()
    print(f"wrote {FIG_MEANS.relative_to(ROOT).as_posix()}  ({FIG_MEANS.stat().st_size:,} bytes)")
    print(f"wrote {FIG_SERIES.relative_to(ROOT).as_posix()}  ({FIG_SERIES.stat().st_size:,} bytes)")
    print(
        f"updated {manifest_path.relative_to(ROOT).as_posix()} "
        f"({manifest_rows} outputs listed, sha256={manifest_sha})"
    )
    print(f"raw file sha256={final_sha} (unchanged)")
    print("status: PASSED")
    return 0


def main() -> int:
    try:
        return run()
    except ValidationError as exc:
        print(f"[STOP] {exc}", file=sys.stderr)
        print("No output was published for this step.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
