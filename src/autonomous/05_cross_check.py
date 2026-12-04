"""Step 05 - agent-performed self-check of the crude result.

Recomputes category counts and means from data/raw/day.csv using only the
Python standard library (`csv`), with exact integer sums, and compares them
with results/autonomous/primary_contrast.csv produced by the pandas path.

This is an *agent-performed self-check* of the autonomous pipeline. It is not
independent verification by the user, and it does not substitute for the
Excel hand-check that was declined for this run.

Writes: results/autonomous/self_check.md
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict

import _common as c


def read_raw():
    with open(c.RAW, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            yield row


def read_primary():
    with open(c.OUT / "primary_contrast.csv", newline="", encoding="utf-8") as fh:
        return {r["weathersit"]: r for r in csv.DictReader(fh)}


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    n = defaultdict(int)
    total = defaultdict(int)
    rows = 0
    for row in read_raw():
        rows += 1
        cat = int(row["weathersit"])
        n[cat] += 1
        total[cat] += int(row["cnt"])

    means = {k: total[k] / n[k] for k in (1, 2, 3)}
    gap = means[3] - means[1]

    prim = read_primary()
    diffs = {}
    ok = True
    for cat in (1, 2, 3):
        n_p = int(prim[str(cat)]["n"])
        mean_p = float(prim[str(cat)]["mean_cnt"])
        diffs[f"n_cat{cat}"] = abs(n[cat] - n_p)
        diffs[f"mean_cat{cat}"] = abs(means[cat] - mean_p)
    gap_p = float(prim["3 minus 1"]["mean_cnt"])
    diffs["gap_3_minus_1"] = abs(gap - gap_p)
    diffs["rows"] = abs(rows - 731)
    worst = max(diffs.values())
    ok = worst < 1e-9

    lines = [
        "# Agent-performed self-check of the crude contrast",
        "",
        f"Produced by `src/autonomous/05_cross_check.py` at {c.utcnow()}.",
        "",
        "Method: a second code path that reads `data/raw/day.csv` with the standard",
        "library `csv` module only (no pandas, no numpy), accumulates exact integer",
        "sums, and divides once per category. The result is compared with",
        "`results/autonomous/primary_contrast.csv`.",
        "",
        "This is a self-check performed by the analysing agent. It is **not**",
        "independent verification performed by the user, and it does not replace the",
        "manual check from raw data that was declined for this run.",
        "",
        "## Recomputed values (stdlib path)",
        "",
        "| weathersit | n | Sum cnt | Mean cnt |",
        "|---|---|---|---|",
    ]
    for cat in (1, 2, 3):
        lines.append(f"| {cat} | {n[cat]} | {total[cat]:,} | {means[cat]:,.6f} |")
    lines += [
        "",
        f"mean(3) - mean(1) = {means[3]:,.6f} - {means[1]:,.6f} = **{gap:,.6f}** rentals/day.",
        "",
        "## Comparison with the pandas path",
        "",
        "| Quantity | Absolute difference |",
        "|---|---|",
    ]
    for k, v in diffs.items():
        lines.append(f"| {k} | {v:.3e} |")
    lines += [
        "",
        f"Largest absolute difference: {worst:.3e}. Tolerance: 1e-9.",
        "",
        f"**Result: {'AGREEMENT' if ok else 'DISAGREEMENT - investigate before use'}**",
        "",
        "The sums are integers below 2^53, so exact agreement is expected; the check",
        "tests the aggregation path rather than floating-point tolerance.",
        "",
        f"Rows read in the stdlib path: {rows}.",
    ]

    c.write_text("self_check.md", "\n".join(lines) + "\n", overwrite)

    print(f"stdlib n={dict(n)} total={dict(total)} gap={gap:.6f} "
          f"max_diff={worst:.3e} ok={ok}")
    if not ok:
        raise SystemExit("Self-check disagreement; investigate before reporting.")


if __name__ == "__main__":
    main()
