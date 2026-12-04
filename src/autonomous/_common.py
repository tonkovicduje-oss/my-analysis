"""Shared paths, hashing and output helpers for the autonomous pipeline.

Records are written only under results/autonomous/. Existing outputs are
refused unless the caller passes --overwrite deliberately.
"""

from __future__ import annotations

import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "day.csv"
HASH_RECORD = ROOT / "results" / "raw_file_hash.txt"
OUT = ROOT / "results" / "autonomous"
FIG = OUT / "figures"
LOG = OUT / "logs"

# Formula exactly as fixed in plan.md section 5, written in patsy syntax.
# Plan text uses `C(weathersit, ref=1)`; patsy requires Treatment(reference=1).
# Same reference category, same model.
FORMULA = (
    "cnt ~ C(weathersit, Treatment(reference=1)) + temp + hum + windspeed "
    "+ C(mnth) + C(yr) + C(weekday) + holiday"
)
RHS = (
    "C(weathersit, Treatment(reference=1)) + temp + hum + windspeed "
    "+ C(mnth) + C(yr) + C(weekday) + holiday"
)
FORMULA_AS_IN_PLAN = (
    "cnt ~ C(weathersit, ref=1) + temp + hum + windspeed "
    "+ C(mnth) + C(yr) + C(weekday) + holiday"
)

Z975 = 1.959963984540054  # normal 95% two-sided critical value

EXPECTED_COLUMNS = [
    "instant", "dteday", "season", "yr", "mnth", "holiday", "weekday",
    "workingday", "weathersit", "temp", "atemp", "hum", "windspeed",
    "casual", "registered", "cnt",
]


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pinned_record() -> dict:
    """Read the only permitted earlier results file."""
    text = HASH_RECORD.read_text(encoding="utf-8")
    sha = re.search(r"sha256\s*:\s*([0-9a-fA-F]{64})", text)
    size = re.search(r"size_bytes\s*:\s*(\d+)", text)
    if not sha or not size:
        raise SystemExit("Could not parse results/raw_file_hash.txt")
    return {"sha256": sha.group(1).lower(), "size_bytes": int(size.group(1))}


def ensure_dirs() -> None:
    for d in (OUT, FIG, LOG):
        d.mkdir(parents=True, exist_ok=True)


def _target(relpath: str) -> Path:
    p = OUT / relpath
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def guard(relpath: str, overwrite: bool) -> Path:
    p = _target(relpath)
    if p.exists() and not overwrite:
        raise SystemExit(
            f"Refusing to overwrite existing output: {p}\n"
            f"Preserve earlier results; re-run with --overwrite only if intended."
        )
    return p


def write_text(relpath: str, text: str, overwrite: bool = False) -> Path:
    p = guard(relpath, overwrite)
    p.write_text(text, encoding="utf-8", newline="\n")
    return p


def write_df(df, relpath: str, overwrite: bool = False) -> Path:
    p = guard(relpath, overwrite)
    df.to_csv(p, index=False, encoding="utf-8", lineterminator="\n")
    return p


def overwrite_flag(argv: list[str]) -> bool:
    unknown = [a for a in argv[1:] if a != "--overwrite"]
    if unknown:
        raise SystemExit(f"Unknown arguments: {unknown}")
    return "--overwrite" in argv


def fmt(x, nd: int = 3) -> str:
    if x is None:
        return "undefined"
    try:
        if x != x:  # NaN
            return "undefined"
    except TypeError:
        return str(x)
    return f"{x:,.{nd}f}"
