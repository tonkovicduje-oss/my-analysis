"""Step 07 - final verification: raw-data hash and artifact inventory.

Re-verifies the SHA-256 of data/raw/day.csv against results/raw_file_hash.txt
after all analysis, hashes every artifact produced under results/autonomous/,
and records the outcome.

Writes: results/autonomous/final_verification.md,
        results/autonomous/artifacts_manifest.csv
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

import _common as c

EXCLUDE = {"run_manifest.csv", "environment.csv", "artifacts_manifest.csv",
           "final_verification.md"}


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    pinned = c.pinned_record()
    actual_sha = c.sha256_of(c.RAW)
    actual_size = c.RAW.stat().st_size
    sha_ok = actual_sha == pinned["sha256"]
    size_ok = actual_size == pinned["size_bytes"]

    manifest_ok = actual_sha in (c.OUT / "input_manifest.md").read_text(encoding="utf-8")

    rows = []
    for p in sorted(Path(c.OUT).rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(c.OUT).as_posix()
        if rel in EXCLUDE:
            continue
        rows.append({"artifact": rel, "bytes": p.stat().st_size, "sha256": c.sha256_of(p)})
    art = pd.DataFrame(rows)
    c.write_df(art, "artifacts_manifest.csv", overwrite)

    all_ok = sha_ok and size_ok and manifest_ok

    L = [
        "# Final verification - autonomous run",
        "",
        f"Produced by `src/autonomous/07_final_verify.py` at {c.utcnow()}.",
        "",
        "## Raw-data hash at completion",
        "",
        "| Field | Value |",
        "|---|---|",
        f"| Recomputed SHA-256 | `{actual_sha}` |",
        f"| Pinned SHA-256 | `{pinned['sha256']}` |",
        f"| SHA-256 match | {'yes' if sha_ok else 'NO'} |",
        f"| Recomputed size (bytes) | {actual_size:,} |",
        f"| Pinned size (bytes) | {pinned['size_bytes']:,} |",
        f"| Size match | {'yes' if size_ok else 'NO'} |",
        f"| Same hash recorded at start of run | {'yes' if manifest_ok else 'NO'} |",
        f"| **Status** | **{'PASS' if all_ok else 'FAIL'}** |",
        "",
        "The input file was opened read-only for this check; `data/raw/` was not",
        "modified at any point.",
        "",
        "## Artifact inventory",
        "",
        f"{len(art)} files hashed into `results/autonomous/artifacts_manifest.csv`.",
        "The manifest itself, this file, `run_manifest.csv` and `environment.csv` are",
        "excluded from their own inventory.",
        "",
        "## Scope note",
        "",
        "This run covers design checks, the crude contrast, the single adjusted OLS",
        "specification with HAC(maxlags = 7) errors, diagnostics and descriptive",
        "figures. It does not compare against any other implementation; that is a",
        "separate step.",
        "",
    ]
    c.write_text("final_verification.md", "\n".join(L) + "\n", overwrite)

    print(f"sha256={actual_sha} match={sha_ok and size_ok} artifacts={len(art)}")
    if not all_ok:
        raise SystemExit("Final raw-data hash verification failed.")


if __name__ == "__main__":
    main()
