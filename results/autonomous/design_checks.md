# Design checks - autonomous run (outcome-blind)

Produced by `src/autonomous/01_design_checks.py` at 2026-12-03T15:53:48Z.
`cnt`, `casual` and `registered` values are not summarised in this step.

## 1. Schema and value checks

35 checks run; 0 failed.

| Check | Value | Expected | Status |
|---|---|---|---|
| row count | 731 | 731 | PASS |
| column count | 16 | 16 | PASS |
| columns as expected | instant|dteday|season|yr|mnth|holiday|weekday|workingday|weathersit|temp|atemp|hum|windspeed|casual|registered|cnt | instant|dteday|season|yr|mnth|holiday|weekday|workingday|weathersit|temp|atemp|hum|windspeed|casual|registered|cnt | PASS |
| duplicate dates | 0 | 0 | PASS |
| missing cells | 0 | 0 | PASS |
| dates strictly increasing | True | True | PASS |
| date range | 2011-01-01 to 2012-12-31 | 2011-01-01 to 2012-12-31 | PASS |
| yr dtype integer | int64 | integer | PASS |
| mnth dtype integer | int64 | integer | PASS |
| holiday dtype integer | int64 | integer | PASS |
| weekday dtype integer | int64 | integer | PASS |
| workingday dtype integer | int64 | integer | PASS |
| weathersit dtype integer | int64 | integer | PASS |
| cnt dtype integer | int64 | integer | PASS |
| yr values | [0, 1] | [0, 1] | PASS |
| mnth range | 1-12 | 1-12 | PASS |
| holiday values | [0, 1] | [0, 1] | PASS |
| weekday range | 0-6 | 0-6 | PASS |
| workingday values | [0, 1] | [0, 1] | PASS |
| weathersit values observed | [1, 2, 3] | 1, 2, 3 | PASS |
| temp non-negative | min=0.05913040 | >= 0 | PASS |
| temp within 0-1 | min=0.05913040, max=0.86166700 | 0 <= x <= 1 | PASS |
| atemp non-negative | min=0.07906960 | >= 0 | PASS |
| atemp within 0-1 | min=0.07906960, max=0.84089600 | 0 <= x <= 1 | PASS |
| hum non-negative | min=0.00000000 | >= 0 | PASS |
| hum within 0-1 | min=0.00000000, max=0.97250000 | 0 <= x <= 1 | PASS |
| windspeed non-negative | min=0.02239170 | >= 0 | PASS |
| windspeed within 0-1 | min=0.02239170, max=0.50746300 | 0 <= x <= 1 | PASS |
| weekday matches 0=Sunday..6=Saturday inference | 0 | 0 mismatches | PASS |
| holiday days total | 21 | 21 | PASS |
| non-Monday holiday days | 6 | 6 | PASS |
| category 3 days in 2011 (yr=0) | 15 | 15 | PASS |
| category 3 days in 2012 (yr=1) | 6 | 6 | PASS |
| design matrix columns | 25 | 25 | PASS |
| design matrix rank equals columns | 25 | 25 | PASS |

Machine-readable: `results/autonomous/checks.csv`.

## 2. Weather category counts

| weathersit | Days | Share of 731 | Observed |
|---|---|---|---|
| 1 | 463 | 0.6334 | yes |
| 2 | 247 | 0.3379 | yes |
| 3 | 21 | 0.0287 | yes |
| 4 | 0 | 0.0000 | no |

Category 4 has zero observed days; no mean or contrast involving it can
be estimated. It is retained in every table as `n = 0`, not as zero rentals.

Source: `results/autonomous/weathersit_counts.csv`.

## 3. Cross-tabulation thin cells

Thin cells are counted over the three observed categories (1-3). The
category-4 row is empty by construction in every table (0 days in all
12 + 2 + 7 = 21 cells) and is not counted again here.

| Table | Cells checked | n = 0 | 1 <= n <= 4 | Empty cells | Thin cells |
|---|---|---|---|---|---|
| weathersit x mnth | 36 | 3 | 8 | weathersit=3, mnth=5; weathersit=3, mnth=6; weathersit=3, mnth=8 | weathersit=3, mnth=1 (n=1); weathersit=3, mnth=2 (n=1); weathersit=3, mnth=3 (n=2); weathersit=3, mnth=4 (n=2); weathersit=3, mnth=7 (n=1); weathersit=3, mnth=9 (n=3); weathersit=3, mnth=11 (n=3); weathersit=3, mnth=12 (n=3) |
| weathersit x yr | 6 | 0 | 0 | - | - |
| weathersit x weekday | 21 | 1 | 5 | weathersit=3, weekday=5 | weathersit=3, weekday=0 (n=1); weathersit=3, weekday=1 (n=2); weathersit=3, weekday=2 (n=4); weathersit=3, weekday=4 (n=3); weathersit=3, weekday=6 (n=4) |

Source: `results/autonomous/thin_cells.csv`, `weathersit_crosstabs.csv`.

## 4. Weekday encoding - inferred, not documented

`(pandas dayofweek + 1) mod 7` reproduces the `weekday` column with 0 mismatches across 731 days, consistent with
0 = Sunday ... 6 = Saturday. This mapping is **inferred from the data**, not
documented in `Readme.txt`; any day names below carry that caveat.

## 5. Holiday distribution (design note)

| weekday | Inferred label | Holiday days | All days |
|---|---|---|---|
| 0 | Sunday | 0 | 105 |
| 1 | Monday | 15 | 105 |
| 2 | Tuesday | 1 | 104 |
| 3 | Wednesday | 1 | 104 |
| 4 | Thursday | 2 | 104 |
| 5 | Friday | 2 | 104 |
| 6 | Saturday | 0 | 105 |

21 holiday days, all on weekdays, 15 on Mondays (inferred label); with `C(weekday)` in the model only 6 non-Monday holidays inform the holiday term.

Source: `results/autonomous/holiday_weekday.csv`.

Category 3 days by year (for later interpretation): 2011 = 15, 2012 = 6.

## 6. Design matrix rank and condition

| Property | Value |
|---|---|
| rows | 731 |
| columns_including_intercept | 25 |
| matrix_rank | 25 |
| exact_collinearity | no |
| condition_number_2norm | 34.008153 |
| smallest_singular_value | 1.205187e+00 |
| largest_singular_value | 40.986182 |

Rank equals the number of columns, so there is no exact collinearity.
The condition number is computed on the 2-norm of the design matrix with
normalized weather covariates and 0/1 dummies; it is scale-dependent and is
reported as a diagnostic, not as a pass/fail threshold.

Source: `results/autonomous/design_matrix_summary.csv`.

## 7. Row ledger

Rows read: 731. Rows used: 731. Rows dropped: 0. No filter,
merge or exclusion is applied in this step.

