"""Run the complete autonomous pipeline in order.

Usage (as required by the project): uv run python src/autonomous/run_all.py
Add --overwrite only when deliberately regenerating existing outputs.

Writes: results/autonomous/logs/*.log, results/autonomous/environment.csv,
        results/autonomous/run_manifest.csv
(step 07 writes artifacts_manifest.csv and final_verification.md)
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path

import _common as c

SCRIPTS = [
    "00_hash_gate.py",
    "01_design_checks.py",
    "02_primary_contrast.py",
    "03_adjusted_model.py",
    "04_diagnostics.py",
    "05_cross_check.py",
    "06_plots.py",
    "07_final_verify.py",
]


def uv_version() -> str:
    candidates = [os.environ.get("UV_EXE"),
                  str(Path.home() / ".local" / "bin" / "uv.exe"),
                  "uv"]
    for cand in candidates:
        if not cand:
            continue
        try:
            out = subprocess.run([cand, "--version"], capture_output=True, text=True, timeout=30)
            if out.returncode == 0:
                return out.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            continue
    return "not found"


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    import matplotlib
    import numpy
    import pandas
    import scipy
    import statsmodels

    env = pandas.DataFrame([
        {"component": "python", "version": sys.version.replace("\n", " ").strip()},
        {"component": "statsmodels", "version": statsmodels.__version__},
        {"component": "numpy", "version": numpy.__version__},
        {"component": "pandas", "version": pandas.__version__},
        {"component": "scipy", "version": scipy.__version__},
        {"component": "matplotlib", "version": matplotlib.__version__},
        {"component": "uv", "version": uv_version()},
        {"component": "platform", "version": platform.platform()},
        {"component": "executable", "version": sys.executable},
        {"component": "model_name", "version": "DeepSeek V4.1 Flash Free"},
        {"component": "model_id", "version": "opencode/deepseek-v4.1-flash-free"},
        {"component": "model_build_version", "version": "not exposed by harness; none asserted"},
    ])
    c.write_df(env, "environment.csv", overwrite)

    rows = []
    failed = False
    for name in SCRIPTS:
        script = c.ROOT / "src" / "autonomous" / name
        started = c.utcnow()
        cmd = [sys.executable, str(script)] + (["--overwrite"] if overwrite else [])
        proc = subprocess.run(
            cmd,
            cwd=str(c.ROOT), capture_output=True, text=True,
        )
        finished = c.utcnow()
        log_path = c.LOG / (Path(name).stem + ".log")
        log_path.write_text(
            f"$ uv run python src/autonomous/{name}\n"
            f"started  : {started}\nfinished : {finished}\n"
            f"exit code: {proc.returncode}\n\n"
            f"--- stdout ---\n{proc.stdout}\n--- stderr ---\n{proc.stderr}\n",
            encoding="utf-8", newline="\n",
        )
        rows.append({
            "script": f"src/autonomous/{name}",
            "started_utc": started,
            "finished_utc": finished,
            "exit_code": proc.returncode,
            "log": f"logs/{log_path.name}",
        })
        if proc.returncode != 0:
            failed = True
            print(f"FAILED {name} (exit {proc.returncode}); see {log_path}")
            break
        print(f"ok {name}")

    manifest = pandas.DataFrame(rows)
    c.write_df(manifest, "run_manifest.csv", overwrite)

    if failed:
        raise SystemExit("Pipeline stopped on a failing step; manifest written.")


if __name__ == "__main__":
    main()
