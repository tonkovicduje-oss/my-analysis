"""Build Concern 11 evidence: reconstructed originals, ledger, comparison report.

Reads reconstructed files from the temp folder (built from recorded tool output)
and the current originals. Writes only under evidence/concern11/.
"""
import csv, hashlib, io, pathlib, shutil

base = pathlib.Path(r"C:\Users\Karlo\my-analysis")
temp = pathlib.Path(r"C:\Users\Karlo\AppData\Local\Temp\opencode")
dest = base / "evidence" / "concern11" / "reconstructed_from_logs"
dest.mkdir(parents=True, exist_ok=True)

manifest = {
    r["output_path"]: r
    for r in csv.DictReader(open(base / "results/workflow/manifest.csv", encoding="utf-8"))
}

files = [
    ("weather_summary.csv", temp / "weather_summary_reconstructed.csv"),
    ("headline.csv", temp / "headline_reconstructed.csv"),
    ("coefficients.csv", temp / "coefficients_reconstructed.csv"),
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

ledger = []
for name, src in files:
    b = src.read_bytes()
    out = dest / name
    out.write_bytes(b)
    key = f"results/workflow/{name}"
    exp = manifest[key]
    ledger.append({
        "file": name,
        "source": "reconstructed from recorded Get-Content output in opencode.db",
        "bytes": len(b),
        "sha256": sha(b),
        "manifest_bytes": exp["bytes"],
        "manifest_sha256": exp["sha256"],
        "bytes_match": str(len(b) == int(exp["bytes"])).lower(),
        "sha256_match": str(sha(b) == exp["sha256"]).lower(),
        "line_endings": "CRLF" if b"\r\n" in b else "LF",
        "ends_with_newline": str(b.endswith(b"\n")).lower(),
    })

with open(dest / "reconstruction_ledger.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(ledger[0].keys()))
    w.writeheader()
    w.writerows(ledger)

print("WROTE", dest / "reconstruction_ledger.csv")
for row in ledger:
    print(row["file"], "bytes", row["bytes"], "sha_match", row["sha256_match"])

# Detailed comparison report
def load(path):
    return list(csv.reader(io.StringIO(path.read_text(encoding="utf-8"))))

def info(b):
    return (f"bytes={len(b)} sha256={sha(b)} crlf={b.count(b'\r\n')} "
            f"lf={b.count(b'\n')} bom={b[:3] == b'\xef\xbb\xbf'} "
            f"ends_newline={b.endswith(b'\n')}")

lines = []
lines.append("Concern 11 - reconstructed original vs current file")
lines.append("Reconstructed files are rebuilt from recorded Get-Content output in")
lines.append("C:\\Users\\Karlo\\.local\\share\\opencode\\opencode.db and verified against")
lines.append("the sha256 and byte count recorded in results/workflow/manifest.csv.")
lines.append("Current files are the preserved post-rewrite versions.")
lines.append("")

numeric_cols = {
    "weather_summary.csv": ["mean_cnt", "sd_cnt", "median_cnt"],
    "headline.csv": ["value"],
    "coefficients.csv": ["estimate", "std_err_hac", "statistic", "p_value",
                          "ci_95_low", "ci_95_high"],
}

for name, src in files:
    rb = src.read_bytes()
    cb = (base / "results/workflow" / name).read_bytes()
    rrows, crows = load(src), load(base / "results/workflow" / name)
    lines.append("=" * 88)
    lines.append(name)
    lines.append(f"  reconstructed: {info(rb)}")
    lines.append(f"  current      : {info(cb)}")
    lines.append(f"  rows: reconstructed={len(rrows)} current={len(crows)}; "
                 f"header identical={rrows[0] == crows[0]}")
    diffs = []
    for i in range(1, min(len(rrows), len(crows))):
        for j, col in enumerate(rrows[0]):
            rv, cv = rrows[i][j], crows[i][j]
            if rv != cv:
                diffs.append((i + 1, col, rv, cv))
    lines.append(f"  differing cells: {len(diffs)}")
    for ln, col, rv, cv in diffs:
        lines.append(f"    line {ln} [{col}]: {rv!r} -> {cv!r}")
    # numeric summary
    for col in numeric_cols[name]:
        j = rrows[0].index(col)
        max_abs = 0.0
        max_rel = 0.0
        n = 0
        for i in range(1, len(rrows)):
            rv, cv = rrows[i][j], crows[i][j]
            if rv == "" or cv == "":
                continue
            try:
                a, b = float(rv), float(cv)
            except ValueError:
                continue
            n += 1
            d = abs(a - b)
            max_abs = max(max_abs, d)
            if a != 0:
                max_rel = max(max_rel, d / abs(a))
        lines.append(f"  {col}: n={n} max_abs_diff={max_abs:.3e} max_rel_diff={max_rel:.3e}")
    lines.append("")

(base / "evidence" / "concern11" / "comparison.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("WROTE", base / "evidence" / "concern11" / "comparison.txt")
print("\n".join(lines[-20:]))
