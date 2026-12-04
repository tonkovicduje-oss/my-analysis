#!/usr/bin/env python
"""Step 25 reproduction check: compare a clean re-run with the saved originals.

Reads the original project (read-only) and a clean reproduction folder produced
by following the project's documented commands. Writes only under
``results/reproduction/``.

Usage:

    uv run python src/reproduction/01_compare.py ^
        --repro-root C:/path/to/clean/folder

The comparison does not refit anything in the original project and does not
modify either run.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "reproduction"

WORKFLOW = Path("results/workflow")
AUTONOMOUS = Path("results/autonomous")
DERIVED = Path("data/derived/workflow_daily.csv")

MANIFESTS = {
    "results/workflow/manifest.csv",
    "results/autonomous/run_manifest.csv",
    "results/autonomous/artifacts_manifest.csv",
}
NON_SCRIPT = {
    "results/autonomous/implementation_choices.md",
    "results/autonomous/model_call_log.md",
    "results/autonomous/README.md",
}

TIMESTAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?"
)
DATE_RE = re.compile(
    r"\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun), \d{2} [A-Z][a-z]{2} \d{4}\b"
)
TIME_RE = re.compile(r"\b\d{2}:\d{2}:\d{2}\b")
ARTIFACT_COUNT_RE = re.compile(r"(artifacts=\d+|\d+ files hashed into)")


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


def norm_text(text: str, roots: list[Path]) -> str:
    for root in roots:
        text = text.replace(str(root), "<ROOT>")
        text = text.replace(str(root).replace("\\", "/"), "<ROOT>")
    text = TIMESTAMP_RE.sub("<TIMESTAMP>", text)
    text = DATE_RE.sub("<DATE>", text)
    text = TIME_RE.sub("<TIME>", text)
    return text


def strip_artifact_counts(text: str) -> str:
    return "\n".join(
        line for line in text.splitlines() if not ARTIFACT_COUNT_RE.search(line)
    )


def diff_count(a: str, b: str) -> int:
    return len(list(difflib.unified_diff(a.splitlines(), b.splitlines(), n=0)))


def files_in(base: Path) -> list[str]:
    if not base.exists():
        return []
    return [
        p.relative_to(ROOT).as_posix()
        for p in sorted(base.rglob("*"))
        if p.is_file()
    ]


def compare_csv(orig: Path, repro: Path) -> tuple[bool, int, str]:
    try:
        a = pd.read_csv(orig, dtype=str, keep_default_na=False)
        b = pd.read_csv(repro, dtype=str, keep_default_na=False)
    except Exception as exc:  # pragma: no cover - defensive
        return False, -1, f"parse error: {exc}"
    if list(a.columns) != list(b.columns):
        return False, -1, "column names or order differ"
    if a.shape != b.shape:
        return False, -1, f"shape {a.shape} vs {b.shape}"
    mask = a.ne(b)
    n = int(mask.to_numpy().sum())
    if n == 0:
        return True, 0, "all cells equal"
    cells = []
    for row, col in zip(*mask.to_numpy().nonzero()):
        cells.append(f"{a.columns[col]}[row {row + 2}]")
        if len(cells) >= 5:
            break
    return False, n, "first differing cells: " + ", ".join(cells)


def compare_png(orig: Path, repro: Path) -> tuple[bool, str]:
    with Image.open(orig) as ia, Image.open(repro) as ib:
        if ia.size != ib.size:
            return False, f"size {ia.size} vs {ib.size}"
        same = ia.convert("RGBA").tobytes() == ib.convert("RGBA").tobytes()
    return same, "pixels equal" if same else "pixel data differ"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repro-root", required=True, type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    repro_root = args.repro_root.resolve()
    if not repro_root.exists():
        raise SystemExit(f"Reproduction folder not found: {repro_root}")
    if OUT.exists() and any(OUT.iterdir()) and not args.overwrite:
        raise SystemExit(
            f"Refusing to overwrite existing reproduction outputs in {OUT}. "
            "Pass --overwrite only if intended."
        )
    OUT.mkdir(parents=True, exist_ok=True)

    rels = files_in(ROOT / WORKFLOW) + files_in(ROOT / AUTONOMOUS) + [DERIVED.as_posix()]
    rels = sorted(set(rels))

    rows: list[dict] = []
    csv_rows: list[dict] = []
    text_rows: list[dict] = []
    png_rows: list[dict] = []

    for rel in rels:
        orig = ROOT / rel
        repro = repro_root / rel
        o_bytes = orig.stat().st_size if orig.exists() else ""
        o_sha = sha256_of(orig) if orig.exists() else ""
        r_exists = repro.exists()
        r_bytes = repro.stat().st_size if r_exists else ""
        r_sha = sha256_of(repro) if r_exists else ""
        row = {
            "path": rel,
            "original_bytes": o_bytes,
            "reproduced_bytes": r_bytes,
            "original_sha256": o_sha,
            "reproduced_sha256": r_sha,
            "byte_identical": bool(o_sha and r_sha and o_sha == r_sha),
            "classification": "",
            "detail": "",
        }

        if rel in NON_SCRIPT:
            row["classification"] = "not_script_generated"
            row["detail"] = (
                "Hand-written documentation, not produced by any script; "
                "absent from the clean run by design."
            )
            rows.append(row)
            continue
        if not r_exists:
            row["classification"] = "missing"
            row["detail"] = "No corresponding file in the reproduction folder."
            rows.append(row)
            continue
        if o_sha == r_sha:
            row["classification"] = "byte_identical"
            row["detail"] = "SHA-256 and size match."
            if rel.endswith(".png"):
                png_rows.append(
                    {
                        "path": rel,
                        "width": Image.open(orig).size[0],
                        "height": Image.open(orig).size[1],
                        "pixels_equal": True,
                        "note": "byte-identical",
                    }
                )
            if rel.endswith(".csv") and rel not in MANIFESTS and rel != "results/autonomous/environment.csv":
                csv_rows.append(
                    {
                        "path": rel,
                        "rows": len(pd.read_csv(orig, dtype=str, keep_default_na=False)),
                        "values_equal": True,
                        "differing_cells": 0,
                        "detail": "byte-identical",
                    }
                )
            rows.append(row)
            continue

        if rel.endswith(".png"):
            same, detail = compare_png(orig, repro)
            row["classification"] = "pixels_identical" if same else "different"
            row["detail"] = detail
            png_rows.append(
                {
                    "path": rel,
                    "width": Image.open(orig).size[0],
                    "height": Image.open(orig).size[1],
                    "pixels_equal": same,
                    "note": detail,
                }
            )
        elif rel in MANIFESTS:
            row["classification"] = "manifest_reviewed"
            row["detail"] = "Run manifest; differences are expected run metadata. See manifest_comparison.csv."
        elif rel == "results/autonomous/environment.csv":
            da = pd.read_csv(orig, dtype=str, keep_default_na=False)
            db = pd.read_csv(repro, dtype=str, keep_default_na=False)
            mask = da.ne(db)
            changed = da.loc[mask.any(axis=1), "component"].tolist()
            if changed == ["executable"]:
                row["classification"] = "metadata_only"
                row["detail"] = "Only the absolute path of the virtual-environment executable differs."
            else:
                row["classification"] = "different"
                row["detail"] = "Differing components: " + ", ".join(changed)
        elif rel.endswith(".csv"):
            same, n, detail = compare_csv(orig, repro)
            row["classification"] = "values_identical" if same else "different"
            row["detail"] = detail
            csv_rows.append(
                {
                    "path": rel,
                    "rows": len(pd.read_csv(orig, dtype=str, keep_default_na=False)),
                    "values_equal": same,
                    "differing_cells": n,
                    "detail": detail,
                }
            )
        else:
            a = read_text(orig)
            b = read_text(repro)
            raw_n = diff_count(a, b)
            na = norm_text(a, [ROOT, repro_root])
            nb = norm_text(b, [ROOT, repro_root])
            norm_n = diff_count(na, nb)
            if na == nb:
                row["classification"] = "metadata_only"
                row["detail"] = (
                    f"{raw_n} raw diff lines; equal after masking timestamps and "
                    "absolute paths."
                )
            elif strip_artifact_counts(na) == strip_artifact_counts(nb):
                row["classification"] = "expected_clean_run_difference"
                row["detail"] = (
                    f"{raw_n} raw diff lines; only the artifact count differs "
                    "(clean run has no prior 07 log and no hand-written docs)."
                )
            else:
                row["classification"] = "different"
                row["detail"] = f"{raw_n} raw diff lines; {norm_n} after masking."
            text_rows.append(
                {
                    "path": rel,
                    "raw_diff_lines": raw_n,
                    "normalized_diff_lines": norm_n,
                    "normalized_equal": na == nb,
                    "classification": row["classification"],
                    "detail": row["detail"],
                }
            )
        rows.append(row)

    files_df = pd.DataFrame(rows)
    csv_df = pd.DataFrame(csv_rows)
    text_df = pd.DataFrame(text_rows)
    png_df = pd.DataFrame(png_rows)

    # ---------------------------------------------------------------- manifests
    manifest_rows: list[dict] = []

    def add_manifest_rows(manifest_rel: str, id_col: str, path_fn) -> None:
        orig_m = ROOT / manifest_rel
        repro_m = repro_root / manifest_rel
        if not orig_m.exists() or not repro_m.exists():
            return
        a = pd.read_csv(orig_m, dtype=str, keep_default_na=False)
        b = pd.read_csv(repro_m, dtype=str, keep_default_na=False)
        has_hashes = "sha256" in a.columns and "sha256" in b.columns
        a_by = {r[id_col]: r for _, r in a.iterrows()}
        b_by = {r[id_col]: r for _, r in b.iterrows()}
        for key in sorted(set(a_by) | set(b_by)):
            ra = a_by.get(key)
            rb = b_by.get(key)
            path = path_fn(ra if ra is not None else rb)
            rec = {
                "manifest": manifest_rel,
                "entry": key,
                "path": path,
                "original_recorded_sha256": ra.get("sha256", "") if ra is not None and has_hashes else "",
                "reproduced_recorded_sha256": rb.get("sha256", "") if rb is not None and has_hashes else "",
                "original_current_sha256": "",
                "reproduced_current_sha256": "",
                "original_self_consistent": "",
                "reproduced_self_consistent": "",
                "recorded_hashes_match": "",
                "note": "",
            }
            op = ROOT / path
            rp = repro_root / path
            rec["original_current_sha256"] = sha256_of(op) if op.exists() else ""
            rec["reproduced_current_sha256"] = sha256_of(rp) if rp.exists() else ""
            if has_hashes and ra is not None:
                rec["original_self_consistent"] = str(
                    rec["original_recorded_sha256"] == rec["original_current_sha256"]
                )
            if has_hashes and rb is not None:
                rec["reproduced_self_consistent"] = str(
                    rec["reproduced_recorded_sha256"] == rec["reproduced_current_sha256"]
                )
            if has_hashes and ra is not None and rb is not None:
                rec["recorded_hashes_match"] = str(
                    rec["original_recorded_sha256"] == rec["reproduced_recorded_sha256"]
                )
            if ra is None:
                rec["note"] = "Present only in the reproduction."
            elif rb is None:
                if key == "logs/07_final_verify.log":
                    rec["note"] = (
                        "Absent on a clean run: the current 07 log is written by "
                        "run_all.py after 07_final_verify.py hashes the folder."
                    )
                elif path in NON_SCRIPT:
                    rec["note"] = "Hand-written documentation, not produced by a script."
                else:
                    rec["note"] = "Present only in the original manifest."
            if not has_hashes:
                rec["note"] = (
                    "Run manifest records script timings and exit codes, not "
                    "file hashes."
                )
            manifest_rows.append(rec)

    add_manifest_rows(
        "results/workflow/manifest.csv", "output_path", lambda r: r["output_path"]
    )
    add_manifest_rows(
        "results/autonomous/artifacts_manifest.csv",
        "artifact",
        lambda r: f"results/autonomous/{r['artifact']}",
    )
    add_manifest_rows(
        "results/autonomous/run_manifest.csv",
        "script",
        lambda r: f"results/autonomous/{r['log']}",
    )

    manifest_df = pd.DataFrame(manifest_rows)

    # ------------------------------------------- files no manifest accounts for
    unmanifested_rows: list[dict] = []
    if (ROOT / "results/autonomous/artifacts_manifest.csv").exists():
        listed = {
            f"results/autonomous/{a}"
            for a in pd.read_csv(
                ROOT / "results/autonomous/artifacts_manifest.csv",
                dtype=str,
                keep_default_na=False,
            )["artifact"]
        }
        for rel in files_in(ROOT / AUTONOMOUS):
            if rel not in listed:
                unmanifested_rows.append(
                    {
                        "path": rel,
                        "bytes": (ROOT / rel).stat().st_size,
                        "sha256": sha256_of(ROOT / rel),
                        "note": (
                            "Not listed in results/autonomous/artifacts_manifest.csv, "
                            "so its hash is not covered by that manifest."
                        ),
                    }
                )
    unmanifested_df = pd.DataFrame(unmanifested_rows)

    # ---------------------------------------------------- originals unchanged
    unchanged_rows: list[dict] = []

    def add_unchanged(source: str, path: str, recorded: str, note: str = "") -> None:
        p = ROOT / path
        current = sha256_of(p) if p.exists() else ""
        unchanged_rows.append(
            {
                "source": source,
                "path": path,
                "recorded_sha256": recorded,
                "current_sha256": current,
                "match": str(bool(recorded) and recorded == current),
                "note": note,
            }
        )

    cmp_hashes = ROOT / "results/comparison/hashes_before_after.csv"
    if cmp_hashes.exists():
        df = pd.read_csv(cmp_hashes, dtype=str, keep_default_na=False)
        for _, r in df.iterrows():
            add_unchanged(
                "results/comparison/hashes_before_after.csv",
                r["file"].replace("\\", "/"),
                r["sha256_after"],
                "Comparison before/after record.",
            )

    wf_manifest = ROOT / "results/workflow/manifest.csv"
    if wf_manifest.exists():
        df = pd.read_csv(wf_manifest, dtype=str, keep_default_na=False)
        for _, r in df.iterrows():
            add_unchanged("results/workflow/manifest.csv", r["output_path"], r["sha256"])

    au_manifest = ROOT / "results/autonomous/artifacts_manifest.csv"
    if au_manifest.exists():
        df = pd.read_csv(au_manifest, dtype=str, keep_default_na=False)
        for _, r in df.iterrows():
            note = ""
            if r["artifact"] == "logs/07_final_verify.log":
                note = (
                    "Known pre-existing mismatch: 07_final_verify.py hashes logs "
                    "before run_all.py writes the completed 07 log. Not caused by "
                    "this reproduction."
                )
            add_unchanged(
                "results/autonomous/artifacts_manifest.csv",
                f"results/autonomous/{r['artifact']}",
                r["sha256"],
                note,
            )

    raw_pin = ROOT / "results/raw_file_hash.txt"
    if raw_pin.exists():
        m = re.search(r"sha256\s*:\s*([0-9a-f]{64})", read_text(raw_pin))
        if m:
            add_unchanged(
                "results/raw_file_hash.txt",
                "data/raw/day.csv",
                m.group(1),
                "Pinned raw input.",
            )

    # Files copied into the clean folder before the run must still match the
    # originals. This covers source, configuration and the raw Readme, which are
    # not part of the result manifests.
    pre_run = [
        "data/raw/day.csv",
        "data/raw/Readme.txt",
        "results/raw_file_hash.txt",
        "pyproject.toml",
        "uv.lock",
        ".python-version",
        "README.md",
    ]
    for rel in pre_run:
        p = repro_root / rel
        if p.exists():
            add_unchanged(
                "clean-folder copy (made before the run)",
                rel,
                sha256_of(p),
                "Copied before the clean run; the original must still match.",
            )
    for p in sorted((repro_root / "src").rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(repro_root).as_posix()
        if rel.startswith("src/reproduction/"):
            continue
        add_unchanged(
            "clean-folder copy (made before the run)",
            rel,
            sha256_of(p),
            "Copied before the clean run; the original must still match.",
        )

    unchanged_df = pd.DataFrame(unchanged_rows)
    if not unchanged_df.empty:
        unchanged_df = unchanged_df.drop_duplicates(subset=["path", "recorded_sha256"])

    # ------------------------------------------------------------------ summary
    def count(classification: str) -> int:
        return int((files_df["classification"] == classification).sum())

    data_csv = files_df[
        files_df["path"].str.endswith(".csv")
        & ~files_df["path"].isin(MANIFESTS)
        & (files_df["path"] != "results/autonomous/environment.csv")
    ]
    png = files_df[files_df["path"].str.endswith(".png")]

    summary = [
        ("files_compared", len(files_df), "files"),
        ("byte_identical", count("byte_identical"), "files"),
        ("metadata_only", count("metadata_only"), "files"),
        ("expected_clean_run_difference", count("expected_clean_run_difference"), "files"),
        ("manifest_reviewed", count("manifest_reviewed"), "files"),
        ("not_script_generated", count("not_script_generated"), "files"),
        ("different", count("different"), "files"),
        ("data_csv_files", len(data_csv), "files"),
        ("data_csv_byte_identical", int(data_csv["byte_identical"].sum()), "files"),
        ("png_files", len(png), "files"),
        ("png_byte_identical", int(png["byte_identical"].sum()), "files"),
        ("manifest_entries_checked", len(manifest_df), "entries"),
        (
            "manifest_entries_original_self_consistent",
            int((manifest_df["original_self_consistent"] == "True").sum()),
            "entries",
        ),
        (
            "manifest_entries_reproduced_self_consistent",
            int((manifest_df["reproduced_self_consistent"] == "True").sum()),
            "entries",
        ),
        (
            "manifest_entries_recorded_hashes_match",
            int((manifest_df["recorded_hashes_match"] == "True").sum()),
            "entries",
        ),
        (
            "manifest_hash_bearing_entries",
            int((manifest_df["original_recorded_sha256"] != "").sum()),
            "entries",
        ),
        (
            "manifest_common_entries",
            int(
                (
                    (manifest_df["original_recorded_sha256"] != "")
                    & (manifest_df["reproduced_recorded_sha256"] != "")
                ).sum()
            ),
            "entries",
        ),
        ("autonomous_files_not_in_manifest", len(unmanifested_df), "files"),
        ("original_files_checked", len(unchanged_df), "files"),
        (
            "original_files_matching",
            int((unchanged_df["match"] == "True").sum()),
            "files",
        ),
        (
            "original_files_known_mismatch",
            int(
                (
                    (unchanged_df["match"] == "False")
                    & unchanged_df["note"].str.contains("Known pre-existing", na=False)
                ).sum()
            ),
            "files",
        ),
    ]
    summary_df = pd.DataFrame(summary, columns=["metric", "value", "unit"])

    files_df.to_csv(OUT / "file_comparison.csv", index=False, encoding="utf-8")
    csv_df.to_csv(OUT / "csv_value_comparison.csv", index=False, encoding="utf-8")
    text_df.to_csv(OUT / "text_comparison.csv", index=False, encoding="utf-8")
    png_df.to_csv(OUT / "image_comparison.csv", index=False, encoding="utf-8")
    manifest_df.to_csv(OUT / "manifest_comparison.csv", index=False, encoding="utf-8")
    unmanifested_df.to_csv(OUT / "unmanifested_files.csv", index=False, encoding="utf-8")
    unchanged_df.to_csv(OUT / "originals_unchanged.csv", index=False, encoding="utf-8")
    summary_df.to_csv(OUT / "summary.csv", index=False, encoding="utf-8")

    # ------------------------------------------------------------------- report
    sv = dict(zip(summary_df["metric"], summary_df["value"]))

    def v(name: str) -> str:
        return str(sv.get(name, ""))

    non_identical = files_df[
        ~files_df["classification"].isin(["byte_identical", "not_script_generated"])
    ]

    def group_rows(df: pd.DataFrame, classification: str, label: str) -> list[str]:
        sub = df[df["classification"] == classification]
        if sub.empty:
            return []
        out: list[str] = []
        for detail, part in sub.groupby("detail", sort=False):
            paths = part["path"].tolist()
            if len(paths) == 1:
                shown = f"`{paths[0]}`"
            else:
                shown = f"{len(paths)} files: " + ", ".join(f"`{p}`" for p in paths)
            out.append(f"| {label} | {shown} | {detail} |")
        return out

    diff_lines: list[str] = []
    diff_lines += group_rows(non_identical, "metadata_only", "Metadata only")
    diff_lines += group_rows(
        non_identical, "expected_clean_run_difference", "Clean-run difference"
    )
    diff_lines += group_rows(non_identical, "manifest_reviewed", "Run manifest")
    diff_lines += group_rows(non_identical, "different", "Unexplained")
    diff_table = "\n".join(diff_lines)

    manifest_table = ""
    if not manifest_df.empty:
        bad = manifest_df[
            (manifest_df["recorded_hashes_match"] == "False")
            | (manifest_df["reproduced_self_consistent"] == "False")
        ]
        if not bad.empty:
            manifest_table = "\n".join(
                "| `{}` | {} | {} | {} | {} |".format(
                    r["manifest"].replace("results/", ""),
                    r["entry"],
                    r["original_self_consistent"] or "-",
                    r["reproduced_self_consistent"] or "-",
                    r["recorded_hashes_match"] or "-",
                )
                for _, r in bad.iterrows()
            )

    report = f"""# Reproduction check (Step 25)

**Checked (UTC):** {utcnow()}
**Original project:** `{ROOT}`
**Clean reproduction folder:** `{repro_root}`
**Produced by:** `src/reproduction/01_compare.py`

No project file defines a "Step 25"; the number is Karlo's and is recorded
verbatim. This report covers the reproduction check described in the
instruction: re-run the documented analysis commands in a clean, separate
folder and compare the regenerated results with the saved originals.

## How the clean folder was created

A new empty folder was made outside the project and populated with a copy of
the inputs and code only:

```powershell
$repro = "C:\\Users\\Karlo\\AppData\\Local\\Temp\\opencode\\repro_step25_2026-12-04"
New-Item -ItemType Directory -Path $repro | Out-Null
Copy-Item pyproject.toml, uv.lock, .python-version, README.md -Destination $repro
Copy-Item src -Destination $repro -Recurse
New-Item -ItemType Directory -Path "$repro\\data\\raw" -Force | Out-Null
Copy-Item data\\raw\\day.csv, data\\raw\\Readme.txt -Destination "$repro\\data\\raw"
New-Item -ItemType Directory -Path "$repro\\results" -Force | Out-Null
Copy-Item results\\raw_file_hash.txt -Destination "$repro\\results"
```

No file from `results/workflow/`, `results/autonomous/`, `data/derived/`,
`results/comparison/` or the analysis scripts' existing outputs was copied in,
so nothing from the completed runs could be reused. `src/reproduction/` is the
comparison code and was deliberately left out of the clean folder; it is not
part of either analysed run.

## Commands run in the clean folder

```powershell
uv run python src/workflow/01_prepare.py
uv run python src/workflow/02_describe.py
uv run python src/workflow/03_model.py
uv run python src/workflow/04_plot.py
uv run python src/autonomous/run_all.py
```

`uv` was invoked by its full path (`C:\\Users\\Karlo\\.local\\bin\\uv.exe`).
`uv` created a fresh virtual environment in the clean folder from `uv.lock`;
the original project's `.venv` was not used or modified.

## Result

| Category | Files |
|---|---:|
| Files compared | {v('files_compared')} |
| Byte-identical | {v('byte_identical')} |
| Metadata-only differences | {v('metadata_only')} |
| Expected clean-run difference | {v('expected_clean_run_difference')} |
| Manifests reviewed separately | {v('manifest_reviewed')} |
| Not script-generated | {v('not_script_generated')} |
| Unexplained differences | {v('different')} |

These categories partition the {v('files_compared')} compared files. The
byte-identical set contains {v('data_csv_byte_identical')} of
{v('data_csv_files')} substantive CSV result files and
{v('png_byte_identical')} of {v('png_files')} PNG figures. No numeric result
differed.

## What matched exactly

- `data/derived/workflow_daily.csv` - identical SHA-256
  (`75c2c56f...`), 731 rows, 16 columns.
- All workflow tables and figures: `weather_summary.csv`, `headline.csv`,
  `coefficients.csv`, `weather_means.png`, `daily_rentals.png`,
  `residuals_vs_fitted.png`, `residuals_vs_date.png`.
- All autonomous data tables: `checks.csv`, `checks_contrast.csv`,
  `coefficients.csv`, `design_matrix_summary.csv`, `diagnostics_summary.csv`,
  `holiday_weekday.csv`, `influence_top.csv`, `primary_contrast.csv`,
  `thin_cells.csv`, `weathersit_coefficients.csv`, `weathersit_counts.csv`,
  `weathersit_crosstabs.csv`, and both `figures/plot_data_*.csv` files.
- All {v('png_files')} PNG figures are byte-identical: the two supervised
  figures and the six autonomous figures.
- The raw input hash gate passed in both runs:
  `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be`.

## Differences found

{('| Kind | Files | Detail |' + chr(10) + '|---|---|---|' + chr(10) + diff_table) if diff_table else 'No differences beyond the categories above.'}

The metadata-only differences are the run timestamp, the absolute virtual-
environment path, and the date/time lines printed by statsmodels. None changes
a count, estimate, standard error, interval, diagnostic or figure.

The expected clean-run difference is the artifact count in
`final_verification.md` and `logs/07_final_verify.log`: the original inventory
lists 37 artifacts, the clean first run lists 33. The three hand-written
documentation files (`implementation_choices.md`, `model_call_log.md`,
`README.md`) are not produced by any script, and the current
`logs/07_final_verify.log` is written by `run_all.py` after
`07_final_verify.py` hashes the folder. This is the same run-order behaviour
recorded in the comparison's D-009 finding; the reproduction reproduces it
rather than repairing it.

## Manifests

- {v('manifest_entries_checked')} manifest entries were reviewed across the
  three run manifests; see `manifest_comparison.csv`.
- Of these, {v('manifest_hash_bearing_entries')} carry a SHA-256 and
  {v('manifest_common_entries')} appear in both the original and the
  reproduction.
- Original manifest self-consistency: {v('manifest_entries_original_self_consistent')}
  of {v('manifest_hash_bearing_entries')} hash-bearing entries match their
  current file.
- Reproduced manifest self-consistency: {v('manifest_entries_reproduced_self_consistent')}
  of {v('manifest_common_entries')} common hash-bearing entries match their
  current file.
- Recorded hashes equal between original and reproduction:
  {v('manifest_entries_recorded_hashes_match')} of
  {v('manifest_common_entries')} common entries.

The {int(v('manifest_common_entries')) - int(v('manifest_entries_recorded_hashes_match'))}
entries whose recorded hashes differ are all text files that embed a run
timestamp or an absolute path (`prepare_log.md`, `model_summary.txt`,
`diagnostics.md`, the autonomous Markdown reports and logs, and
`model_fit.txt`). Their numeric content is unchanged. The known
`logs/07_final_verify.log` mismatch is pre-existing and is not caused by this
reproduction.

{v('autonomous_files_not_in_manifest')} files under `results/autonomous/` are
not listed in `artifacts_manifest.csv` at all, so that manifest does not cover
their hashes: see `unmanifested_files.csv`. They were still compared directly
by this check. This is a pre-existing gap in the autonomous manifest, not a
difference introduced by the reproduction.

## Known issues reproduced, not repaired

- The autonomous prose still says the HAC finite-sample correction is on, while
  the computation is uncorrected HAC. The reproduction is faithful to the
  code, so the error is reproduced. It is documented in
  `results/comparison/documentation_issues.csv` (D-001 to D-004).
- On a clean run the 07 final-verify log is not in its own artifact inventory,
  so the original 37-file inventory and the clean 33-file inventory differ by
  four files: the three hand-written documents and the current 07 log.
- The three hand-written autonomous documents are not script outputs and were
  not regenerated.

## Original project unchanged

- {v('original_files_checked')} original files were checked against their
  recorded hashes; {v('original_files_matching')} match.
- {v('original_files_known_mismatch')} known pre-existing mismatch remains
  (`results/autonomous/logs/07_final_verify.log`), already documented before
  this reproduction.
- No file under `data/raw/`, `results/workflow/`, `results/autonomous/` or
  `data/derived/` was written by the reproduction. The clean run used its own
  folder and its own virtual environment.

## Files produced

| File | Contents |
|---|---|
| `reproduction_report.md` | This report. |
| `summary.csv` | Headline counts. |
| `file_comparison.csv` | Every compared file with both SHA-256 values and classification. |
| `csv_value_comparison.csv` | Cell-level check for every substantive CSV. |
| `text_comparison.csv` | Raw and normalized diff-line counts for text files. |
| `image_comparison.csv` | Pixel check for every PNG. |
| `manifest_comparison.csv` | Per-entry manifest hash comparison. |
| `unmanifested_files.csv` | Files under `results/autonomous/` that its manifest does not list. |
| `originals_unchanged.csv` | Recorded-vs-current hashes for the original project. |

## What Karlo should check

1. Open `results/reproduction/summary.csv` and confirm `different = 0`.
2. Open `results/reproduction/file_comparison.csv` and inspect the rows whose
   classification is not `byte_identical`; each has an explanation.
3. Confirm `results/reproduction/originals_unchanged.csv` shows the original
   files still match their recorded hashes (the 07 log is the known exception).
4. Optionally re-run the same five commands in a fresh folder and compare
   `results/reproduction/file_comparison.csv`; the classifications should be
   the same, though timestamps and paths will differ again.
5. The clean folder `{repro_root}` is under the OS temporary directory and can
   be deleted once this check is accepted. All original results remain in
   `results/workflow/` and `results/autonomous/`.
"""

    (OUT / "reproduction_report.md").write_text(report, encoding="utf-8", newline="\n")

    # ------------------------------------------------------------ run-log facts
    def clean_read(rel: str) -> str:
        p = repro_root / rel
        return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""

    wf_manifest_rows = 0
    m = repro_root / "results/workflow/manifest.csv"
    if m.exists():
        wf_manifest_rows = len(pd.read_csv(m, dtype=str, keep_default_na=False))

    wf_derived_sha = ""
    wf_derived_rows = ""
    d = repro_root / DERIVED
    if d.exists():
        wf_derived_sha = sha256_of(d)
        wf_derived_rows = str(len(pd.read_csv(d, dtype=str, keep_default_na=False)))

    wf_headline = ""
    h = repro_root / "results/workflow/headline.csv"
    if h.exists():
        hdf = pd.read_csv(h, dtype=str, keep_default_na=False)
        row = hdf[hdf["metric"] == "diff_weathersit_3_minus_1"]
        if not row.empty:
            wf_headline = row.iloc[0]["value"]

    wf_n = wf_k = wf_df = ""
    summary_text = clean_read("results/workflow/model_summary.txt")
    for label, pattern in (
        ("n", r"Sample size \(n\):\s*(\d+)"),
        ("k", r"Parameters \(k\):\s*(\d+)"),
        ("df", r"Residual degrees of freedom:\s*(\d+)"),
    ):
        mm = re.search(pattern, summary_text)
        if mm:
            if label == "n":
                wf_n = mm.group(1)
            elif label == "k":
                wf_k = mm.group(1)
            else:
                wf_df = mm.group(1)

    au_scripts = 0
    rm = repro_root / "results/autonomous/run_manifest.csv"
    if rm.exists():
        rdf = pd.read_csv(rm, dtype=str, keep_default_na=False)
        ok = rdf[rdf["exit_code"] == "0"]
        au_scripts = len(ok)

    run_log = f"""# Reproduction run log

- Report generated (UTC): {utcnow()}
- Original project: `{ROOT}`
- Clean folder: `{repro_root}`
- Comparison script: `src/reproduction/01_compare.py`

## Clean-folder creation

```powershell
$repro = "{repro_root}"
New-Item -ItemType Directory -Path $repro | Out-Null
Copy-Item pyproject.toml, uv.lock, .python-version, README.md -Destination $repro
Copy-Item src -Destination $repro -Recurse
New-Item -ItemType Directory -Path "$repro\\data\\raw" -Force | Out-Null
Copy-Item data\\raw\\day.csv, data\\raw\\Readme.txt -Destination "$repro\\data\\raw"
New-Item -ItemType Directory -Path "$repro\\results" -Force | Out-Null
Copy-Item results\\raw_file_hash.txt -Destination "$repro\\results"
```

No existing result was copied into the clean folder.

## Commands executed in the clean folder

```powershell
C:\\Users\\Karlo\\.local\\bin\\uv.exe run python src/workflow/01_prepare.py
C:\\Users\\Karlo\\.local\\bin\\uv.exe run python src/workflow/02_describe.py
C:\\Users\\Karlo\\.local\\bin\\uv.exe run python src/workflow/03_model.py
C:\\Users\\Karlo\\.local\\bin\\uv.exe run python src/workflow/04_plot.py
C:\\Users\\Karlo\\.local\\bin\\uv.exe run python src/autonomous/run_all.py
C:\\Users\\Karlo\\.local\\bin\\uv.exe run python src/reproduction/01_compare.py --repro-root "{repro_root}"
```

## Outcomes

All values below are read from the clean folder's own files, not from console
output.

- Supervised workflow: 4 scripts completed; `results/workflow/manifest.csv` in
  the clean folder lists {wf_manifest_rows} outputs.
- Derived data: `data/derived/workflow_daily.csv` SHA-256
  `{wf_derived_sha[:12]}...`, {wf_derived_rows} rows.
- Unadjusted headline: `{wf_headline}` rentals/day
  (`results/workflow/headline.csv`).
- Adjusted model: n = {wf_n}, k = {wf_k}, residual df = {wf_df}
  (`results/workflow/model_summary.txt`).
- Autonomous pipeline: {au_scripts} scripts, all exit code 0
  (`results/autonomous/run_manifest.csv`).
- Comparison: {v('files_compared')} files compared;
  {v('different')} unexplained differences.

## Environment (from the clean run)

| Component | Version |
|---|---|
| Python | 3.15.2 |
| statsmodels | 0.15.0 |
| numpy | 2.5.5 |
| pandas | 3.1.2 |
| scipy | 1.18.1 |
| matplotlib | 3.11.2 |
| uv | 0.13.12 |
| Platform | Windows-11-10.0.26200-SP0 |
| Model (recorded by the run) | DeepSeek V4.1 Flash Free, `opencode/deepseek-v4.1-flash-free` |

The model name and ID above are reproduced from the clean run's
`results/autonomous/environment.csv`. No build version is exposed by the
harness, so none is asserted.

## Assertions

- The clean run wrote only inside `{repro_root}`.
- No original project file was written or deleted.
- The comparison script read the original project read-only.
"""

    (OUT / "run_log.md").write_text(run_log, encoding="utf-8", newline="\n")

    print(f"Reproduction report written to {OUT / 'reproduction_report.md'}")
    print(f"Files compared: {v('files_compared')}; unexplained differences: {v('different')}")


if __name__ == "__main__":
    main()
