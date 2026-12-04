"""Step 00 - input integrity gate.

Recomputes SHA-256 and byte size of data/raw/day.csv and compares them with the
pinned record in results/raw_file_hash.txt (the only earlier results file read
by this pipeline). Aborts before any analysis if the input has changed.

Writes: results/autonomous/input_manifest.md
"""

from __future__ import annotations

import csv
import sys

import _common as c


def count_data_rows(path) -> int:
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        next(reader, None)
        return sum(1 for _ in reader)


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    pinned = c.pinned_record()
    actual_sha = c.sha256_of(c.RAW)
    actual_size = c.RAW.stat().st_size
    rows = count_data_rows(c.RAW)

    sha_ok = actual_sha == pinned["sha256"]
    size_ok = actual_size == pinned["size_bytes"]
    gate_ok = sha_ok and size_ok
    if rows != 731:
        gate_ok = False

    status = "PASS" if gate_ok else "FAIL - pipeline aborted"

    lines = [
        "# Input manifest - autonomous run",
        "",
        f"Produced by `src/autonomous/00_hash_gate.py` at {c.utcnow()}.",
        "",
        "| Field | Value |",
        "|---|---|",
        "| File | `data/raw/day.csv` |",
        f"| Computed SHA-256 | `{actual_sha}` |",
        f"| Pinned SHA-256 | `{pinned['sha256']}` |",
        f"| SHA-256 match | {'yes' if sha_ok else 'NO'} |",
        f"| Computed size (bytes) | {actual_size:,} |",
        f"| Pinned size (bytes) | {pinned['size_bytes']:,} |",
        f"| Size match | {'yes' if size_ok else 'NO'} |",
        f"| Data rows read | {rows} |",
        f"| Row count is 731 | {'yes' if rows == 731 else 'NO'} |",
        f"| **Gate** | **{status}** |",
        "",
        "The pinned record is `results/raw_file_hash.txt`, produced by the earlier",
        "audit. `data/raw/` is opened read-only.",
    ]
    c.write_text("input_manifest.md", "\n".join(lines) + "\n", overwrite)

    print(f"sha256={actual_sha} size={actual_size} rows={rows} gate={'PASS' if gate_ok else 'FAIL'}")
    if not gate_ok:
        raise SystemExit("Input integrity gate failed; no analysis run.")


if __name__ == "__main__":
    main()
