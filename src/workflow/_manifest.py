#!/usr/bin/env python
"""Shared output-to-script manifest for the supervised workflow.

The manifest lists every workflow output that currently exists, with the script
that produced it, its size, row count (CSV only), SHA-256 and modification time.
It is rewritten on each step so it grows with the workflow instead of being
assembled once at the end.

Related choices: C-014 (superseded) and C-018 in ``evidence/choices_workflow.md``.
"""

from __future__ import annotations

import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "results" / "workflow" / "manifest.csv"

# (relative path, producing script, kind, note) in workflow order.
ENTRIES: tuple[tuple[str, str, str, str], ...] = (
    (
        "data/derived/workflow_daily.csv",
        "src/workflow/01_prepare.py",
        "derived_data",
        "validated, date-sorted daily file; 16 raw columns; no exclusions",
    ),
    (
        "results/workflow/prepare_log.md",
        "src/workflow/01_prepare.py",
        "log",
        "step 1 validation log and row-count reconciliation",
    ),
    (
        "results/workflow/weather_summary.csv",
        "src/workflow/02_describe.py",
        "table",
        "count, mean, sample SD and median of cnt by weathersit",
    ),
    (
        "results/workflow/headline.csv",
        "src/workflow/02_describe.py",
        "table",
        "unadjusted headline: mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1)",
    ),
    (
        "results/workflow/coefficients.csv",
        "src/workflow/03_model.py",
        "table",
        "OLS coefficients with HAC(maxlags=7) standard errors and 95% CIs",
    ),
    (
        "results/workflow/model_summary.txt",
        "src/workflow/03_model.py",
        "text",
        "model specification, run identity and statsmodels summary",
    ),
    (
        "results/workflow/diagnostics.md",
        "src/workflow/03_model.py",
        "diagnostics",
        "design-matrix, residual, serial-correlation and influence diagnostics",
    ),
    (
        "results/workflow/residuals_vs_fitted.png",
        "src/workflow/03_model.py",
        "figure",
        "residuals against fitted values",
    ),
    (
        "results/workflow/residuals_vs_date.png",
        "src/workflow/03_model.py",
        "figure",
        "residuals against date",
    ),
    (
        "results/workflow/weather_means.png",
        "src/workflow/04_plot.py",
        "figure",
        "unadjusted mean cnt by weathersit with category counts",
    ),
    (
        "results/workflow/daily_rentals.png",
        "src/workflow/04_plot.py",
        "figure",
        "daily cnt over time with category-3 days marked",
    ),
)

COLUMNS = (
    "output_path",
    "produced_by",
    "kind",
    "rows",
    "bytes",
    "sha256",
    "created_utc",
    "note",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def count_rows(path: Path) -> str:
    """Data rows for a CSV (header excluded); blank for other file types."""
    if path.suffix.lower() != ".csv":
        return ""
    with path.open("r", encoding="utf-8", newline="") as handle:
        total = sum(1 for _ in handle)
    return str(max(total - 1, 0))


def update_manifest() -> tuple[Path, int, str]:
    """Rewrite the manifest from the registry, listing files that exist."""
    rows: list[dict[str, str]] = []
    for relative, script, kind, note in ENTRIES:
        path = ROOT / relative
        if not path.is_file():
            continue
        rows.append(
            {
                "output_path": relative,
                "produced_by": script,
                "kind": kind,
                "rows": count_rows(path),
                "bytes": str(path.stat().st_size),
                "sha256": sha256_file(path),
                "created_utc": datetime.fromtimestamp(
                    path.stat().st_mtime, tz=timezone.utc
                ).isoformat(timespec="seconds"),
                "note": note,
            }
        )

    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    return MANIFEST, len(rows), sha256_file(MANIFEST)
