# Weather and daily bike rentals

How did daily bike-rental demand in Washington, D.C. differ across weather categories in 2011–2012, and did the category 3 versus category 1 difference remain after adjustment? This project answers that question with two independent implementations of the same analysis, a cross-run comparison, and a clean-folder reproduction check.

The results are **associations, not causal effects**.

## Key documents

| Document | Contents |
|---|---|
| [report.md](report.md) | Final report: question, data, unadjusted and adjusted results, verification, limitations. |
| [verification.md](verification.md) | Manual verification checks (Checks 1–12), including the independent Excel calculation. |
| [mistakes.md](mistakes.md) | Error analysis: ten issues, how each was detected, and what was corrected. |
| [reflection.md](reflection.md) | One-page reflection on using an AI agent for the analysis. |
| [plan.md](plan.md) | The analysis plan, fixed before execution. |
| [progress.md](progress.md) | Run history, check counts and status. |

## Agent code

All analysis code is in [src/](src/):

| Path | Role |
|---|---|
| [src/workflow/](src/workflow/) | Supervised implementation: `01_prepare.py`, `02_describe.py`, `03_model.py`, `04_plot.py`. |
| [src/autonomous/](src/autonomous/) | Independent implementation: `00_hash_gate.py` to `07_final_verify.py`, run by `run_all.py`. |
| [src/comparison/](src/comparison/) | Read-only comparison of the two completed runs. |
| [src/reproduction/](src/reproduction/) | Clean-folder reproduction and file comparison. |
| [src/00_audit.py](src/00_audit.py) | Raw-data audit and SHA-256 record. |

## Results

| Path | Contents |
|---|---|
| [results/workflow/](results/workflow/) | Supervised outputs: category summary, headline, coefficients, diagnostics, figures. |
| [results/autonomous/](results/autonomous/) | Autonomous outputs, logs and artifact manifest. |
| [results/comparison/](results/comparison/) | Cross-run comparison: coefficients, diagnostics, claims review, provenance. |
| [results/reproduction/](results/reproduction/) | Clean-folder reproduction report and file comparisons. |
| [results/data_audit.md](results/data_audit.md) | Raw-data audit. |

## Data

- **File:** `data/raw/day.csv` (daily bike rentals, 731 days, 2011-01-01 to 2012-12-31).
- **Source and licence:** UCI Machine Learning Repository, Bike Sharing Dataset; CC BY 4.0. Full attribution and the column reference are in [data/README.md](data/README.md).
- **Integrity:** SHA-256 `a6bcf826782d3c0fbfdcbeead17cd0884185a0dafe8ff10cd48a874ee7ba18be`, pinned in [results/raw_file_hash.txt](results/raw_file_hash.txt).

## Reproduce

Python is run with `uv`. The documented commands are:

```powershell
uv run python src/workflow/01_prepare.py
uv run python src/workflow/02_describe.py
uv run python src/workflow/03_model.py
uv run python src/workflow/04_plot.py
uv run python src/autonomous/run_all.py
uv run python src/comparison/01_compare.py --overwrite
uv run python src/comparison/02_write_documents.py --overwrite
uv run python src/reproduction/01_compare.py --repro-root <clean-folder> --overwrite
```

The last command needs a separate clean copy of the project; see [results/reproduction/reproduction_report.md](results/reproduction/reproduction_report.md) for the exact setup.

## Environment

uv 0.13.12, Python 3.15.2, statsmodels 0.15.0, pandas 3.1.2, numpy 2.5.5, scipy 1.18.1, matplotlib 3.11.2.

## What the analysis found

Category 3 days averaged 1,803.29 rentals per day, against 4,876.79 on category 1 days — an unadjusted difference of −3,073.50 rentals per day. After adjustment for temperature, humidity, wind speed, month, year, weekday and holiday, the estimated difference was −1,981.52 rentals per day (95% CI −2,506.30 to −1,456.75). The full argument, caveats and limitations are in [report.md](report.md).
