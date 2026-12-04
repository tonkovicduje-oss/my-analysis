"""Shared paths, hashing and output helpers for the read-only comparison.

The comparison reads the two completed runs and writes only under
results/comparison/. It never fits a model and never modifies either run.
"""

from __future__ import annotations

import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WF = ROOT / "results" / "workflow"
AU = ROOT / "results" / "autonomous"
OUT = ROOT / "results" / "comparison"
RAW = ROOT / "data" / "raw" / "day.csv"
DERIVED = ROOT / "data" / "derived" / "workflow_daily.csv"


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def ensure_out() -> None:
    OUT.mkdir(parents=True, exist_ok=True)


def guard(relpath: str, overwrite: bool) -> Path:
    p = OUT / relpath
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and not overwrite:
        raise SystemExit(
            f"Refusing to overwrite existing comparison output: {p}\n"
            "Preserve earlier comparison results; pass --overwrite only if intended."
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


def fmt(x, nd: int = 6) -> str:
    if x is None:
        return "not stored"
    try:
        if x != x:  # NaN
            return "not stored"
    except TypeError:
        return str(x)
    if isinstance(x, str):
        return x
    return f"{x:,.{nd}f}"


def short_hash(h: str, n: int = 12) -> str:
    return h[:n] + "..." + h[-6:]


def platform_note() -> str:
    return f"{sys.version.split()[0]} on win32"
