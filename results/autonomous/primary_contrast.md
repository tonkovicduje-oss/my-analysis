# Primary result - crude contrast in daily rentals

Produced by `src/autonomous/02_primary_contrast.py` at 2026-12-03T15:53:49Z.

Outcome: `cnt`, total daily rentals (one row = one calendar day).
Unit of the contrast: rentals per day.

## Row ledger

- Rows read: 731
- Rows used: 731
- Rows dropped: 0 (no filter, merge or exclusion applied)

## Counts and means by weather category (unadjusted)

| weathersit | Days (n) | Mean cnt | SD | SE of mean | Median | Min | Max |
|---|---|---|---|---|---|---|---|
| 1 | 463 | 4,876.786 | 1,879.484 | 87.347 | 4,844 | 431 | 8,714 |
| 2 | 247 | 4,035.862 | 1,809.110 | 115.111 | 4,040 | 605 | 8,362 |
| 3 | 21 | 1,803.286 | 1,240.284 | 270.652 | 1,817 | 22 | 4,639 |
| 4 | 0 | undefined | undefined | undefined | undefined | undefined | undefined |

Category 4 has n = 0 observed days. Its mean is **undefined**, not zero, and
no category-4 row is pooled, estimated or omitted from the table.

## Contrast of interest

```
mean(cnt | weathersit = 3) - mean(cnt | weathersit = 1)
= 1,803.285714 - 4,876.786177
= -3,073.500463 rentals per day
```

Point estimate only. As pre-agreed, no confidence interval is reported for
the crude difference, and no other contrast is computed or selected.

Pre-stated prediction (plan.md section 2): category 3 has fewer rentals than
category 1. The observed crude difference is -3,073.500, i.e. negative; this is consistent with the directional prediction.

This is an unadjusted comparison. Category 3 is concentrated in late 2011
cold months (see `design_checks.md`), so the crude gap mixes weather with
season, year and calendar composition; it is not an adjusted association.

## Integrity checks

| Check | Value | Expected | Status |
|---|---|---|---|
| cnt = casual + registered, max abs difference | 0 | 0 | PASS |
| negative count values | 0 | 0 | PASS |
| rows read | 731 | 731 | PASS |
| rows used | 731 | 731 | PASS |
| rows dropped | 0 | 0 | PASS |

`cnt = casual + registered` holds exactly, so no outcome construction step
was needed. Source: `results/autonomous/checks_contrast.csv`.

All numbers in this file: `results/autonomous/primary_contrast.csv`.

