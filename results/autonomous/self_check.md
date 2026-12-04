# Agent-performed self-check of the crude contrast

Produced by `src/autonomous/05_cross_check.py` at 2026-12-03T15:53:55Z.

Method: a second code path that reads `data/raw/day.csv` with the standard
library `csv` module only (no pandas, no numpy), accumulates exact integer
sums, and divides once per category. The result is compared with
`results/autonomous/primary_contrast.csv`.

This is a self-check performed by the analysing agent. It is **not**
independent verification performed by the user, and it does not replace the
manual check from raw data that was declined for this run.

## Recomputed values (stdlib path)

| weathersit | n | Sum cnt | Mean cnt |
|---|---|---|---|
| 1 | 463 | 2,257,952 | 4,876.786177 |
| 2 | 247 | 996,858 | 4,035.862348 |
| 3 | 21 | 37,869 | 1,803.285714 |

mean(3) - mean(1) = 1,803.285714 - 4,876.786177 = **-3,073.500463** rentals/day.

## Comparison with the pandas path

| Quantity | Absolute difference |
|---|---|
| n_cat1 | 0.000e+00 |
| mean_cat1 | 0.000e+00 |
| n_cat2 | 0.000e+00 |
| mean_cat2 | 0.000e+00 |
| n_cat3 | 0.000e+00 |
| mean_cat3 | 0.000e+00 |
| gap_3_minus_1 | 0.000e+00 |
| rows | 0.000e+00 |

Largest absolute difference: 0.000e+00. Tolerance: 1e-9.

**Result: AGREEMENT**

The sums are integers below 2^53, so exact agreement is expected; the check
tests the aggregation path rather than floating-point tolerance.

Rows read in the stdlib path: 731.
