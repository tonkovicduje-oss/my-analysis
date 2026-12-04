import csv, hashlib, pathlib, io

base = pathlib.Path(r"C:\Users\Karlo\my-analysis")
temp = pathlib.Path(r"C:\Users\Karlo\AppData\Local\Temp\opencode")

pairs = [
    ("weather_summary.csv", temp / "weather_summary_reconstructed.csv"),
    ("headline.csv", temp / "headline_reconstructed.csv"),
    ("coefficients.csv", temp / "coefficients_reconstructed.csv"),
]

def info(b):
    return {
        "bytes": len(b),
        "sha256": hashlib.sha256(b).hexdigest(),
        "bom": b[:3] == b"\xef\xbb\xbf",
        "crlf": b.count(b"\r\n"),
        "lf": b.count(b"\n"),
        "bare_cr": b.count(b"\r") - b.count(b"\r\n"),
        "ends_crlf": b.endswith(b"\r\n"),
        "ends_lf": b.endswith(b"\n"),
    }

for name, rec_path in pairs:
    cur_path = base / "results/workflow" / name
    rb = rec_path.read_bytes()
    cb = cur_path.read_bytes()
    print("=" * 90)
    print(name)
    ri, ci = info(rb), info(cb)
    print(f"  reconstructed: {ri}")
    print(f"  current      : {ci}")
    rt = rb.decode("utf-8")
    ct = cb.decode("utf-8")
    rrows = list(csv.reader(io.StringIO(rt)))
    crows = list(csv.reader(io.StringIO(ct)))
    print(f"  rows: reconstructed={len(rrows)} current={len(crows)}")
    if rrows and crows:
        print(f"  header identical: {rrows[0] == crows[0]}")
    # cell-by-cell
    ndiff = 0
    examples = []
    for i in range(min(len(rrows), len(crows))):
        for j in range(min(len(rrows[i]), len(crows[i]))):
            rv, cv = rrows[i][j], crows[i][j]
            if rv != cv:
                ndiff += 1
                if len(examples) < 12:
                    examples.append((i + 1, rrows[0][j] if j < len(rrows[0]) else f"col{j}", rv, cv))
    print(f"  differing cells: {ndiff}")
    for ln, col, rv, cv in examples:
        print(f"    line {ln} [{col}]: {rv!r} -> {cv!r}")
    print()
