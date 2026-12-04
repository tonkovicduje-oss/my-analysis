# Data documentation — Bike Sharing dataset (daily file)

This file documents the raw data used by this project: what each column means, how
it is encoded, where the definition comes from, and which parts are **not**
established. It is the reference for anyone reading a result produced here.

**This project uses `data/raw/day.csv`, not `hour.csv`.** All analysis in this
repository is on daily aggregates. `hour.csv` is not present in `data/raw/` and is
not used (see §2).

Last updated: 2026-12-02.

---

## 1. Source legend

Every definition below is tagged with where it comes from:

| Tag | Meaning |
|---|---|
| **[R]** | Local `data/raw/Readme.txt`, shipped with the data by the source |
| **[U]** | Upstream UCI dataset page, <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset>, fetched 2026-12-02 |
| **[V]** | Verified in this project by `src/00_audit.py`, written to `results/data_audit.md` |
| **[I]** | **Inference by this project.** Not stated in any source document |

Anything tagged **[I]** is a conclusion drawn from the data itself and could be
wrong even though it fits. Nothing in this file is tagged as documented unless the
source text actually says it.

## 2. Scope: day.csv, not hour.csv

| File | Status in this project |
|---|---|
| `day.csv` | **The file this project uses.** Daily aggregates, 731 rows. |
| `hour.csv` | **Not used.** Not present in `data/raw/` at the time of writing. |
| `Readme.txt` | Documentation shipped by the source, reproduced here. |

The two data files share the same columns **except** `hr`, which exists only in
`hour.csv`. Because this project uses `day.csv`, **`hr` is not part of the dataset
described below** and no hourly analysis is possible from the files in use.

`hour.csv` was observed in `data/raw/` early in this project's audit session and
was absent on re-listing minutes later; no action by this project caused that. If
hourly analysis is ever wanted, the folder must be re-checked and the file hashed
before use.

## 3. What one row is

One row is **one calendar day**: rental counts totalled across all 24 hours of that
date, paired with one daily record of calendar and weather covariates. `dteday` is
unique across all 731 rows and `hr` is absent, so there is no sub-daily resolution
in this file.

## 4. Dimensions and coverage

Figures from `results/data_audit.md` (script `src/00_audit.py`).

| Property | Value |
|---|---|
| Rows | 731 |
| Columns | 16 |
| Date coverage | 2011-01-01 to 2012-12-31 (731 calendar days) |
| Duplicate dates | 0 |
| Full-row duplicates | 0 |
| Missing cells | 0 |
| Negative values in count or weather columns | 0 |

## 5. Column reference

`Units / encoding` describes only what a source states or what the data plainly
shows. Where the source is silent, the cell says so rather than guessing.

### 5.1 Identifiers and date

| Column | Meaning | Units / encoding | Source | Status |
|---|---|---|---|---|
| `instant` | Record index | Integer, 1–731, unique | [R] "record index"; [V] | Documented |
| `dteday` | Date of the daily aggregate | `YYYY-MM-DD` text; unique per row | [R] "date"; [V] | Documented |

### 5.2 Calendar

| Column | Meaning | Units / encoding | Source | Status |
|---|---|---|---|---|
| `season` | Season of the year | Integer 1–4. **[R]** says `1:springer, 2:summer, 3:fall, 4:winter`. **[U]** says `1:winter, 2:spring, 3:summer, 4:fall`. These **disagree**. | [R], [U] conflict | **Conflict — see §7.1** |
| `yr` | Year | `0` = 2011, `1` = 2012 | [R]; [V] 0 mismatches vs `dteday` | Documented |
| `mnth` | Month | Integer 1–12 | [R] "month (1 to 12)"; [V] matches `dteday` | Documented |
| `holiday` | Whether the day is a holiday | 0/1. **[R]** gives the source as the DC government holiday schedule, <http://dchr.dc.gov/page/holiday-schedule> | [R]; [V] 21 days flagged 1 | Documented (jurisdiction-specific) |
| `weekday` | Day of the week | Integer 0–6. **The mapping is not documented.** [I] Consistent with 0 = Sunday … 6 = Saturday (0 mismatches against `dteday`) | [R] "day of the week" only | **Undocumented — see §7.2** |
| `workingday` | Whether the day counts as a working day | 1 = neither weekend nor holiday; 0 otherwise | [R]; [V] no contradictions found | Documented and verified |

### 5.3 Weather category

| Column | Meaning | Units / encoding | Source | Status |
|---|---|---|---|---|
| `weathersit` | Weather situation, as a category | Integer 1–4. Full descriptions in §6. The source presents four categories; only three occur in this file. | [R]; [U]; [V] counts | Documented |

### 5.4 Weather measurements (normalized)

| Column | Meaning | Units / encoding | Source | Status |
|---|---|---|---|---|
| `temp` | Normalized temperature | Rescaled to roughly 0–1. **[R]** "divided to 41 (max)". **[U]** `(t - t_min)/(t_max - t_min)` with `t_min=-8`, `t_max=+39`, marked "only in hourly scale". These **disagree**. | [R], [U] conflict | **No physical unit — see §8** |
| `atemp` | Normalized "feeling" temperature | Rescaled to roughly 0–1. **[R]** "divided to 50 (max)". **[U]** `(t - t_min)/(t_max - t_min)` with `t_min=-16`, `t_max=+50`, marked "only in hourly scale". These **disagree**. | [R], [U] conflict | **No physical unit — see §8** |
| `hum` | Normalized humidity | Rescaled to roughly 0–1. **[R]** and **[U]** both say only "divided to 100 (max)"; neither states whether this is relative humidity or a percentage unit | [R], [U] | **No physical unit — see §8** |
| `windspeed` | Normalized wind speed | Rescaled to roughly 0–1. **[R]** and **[U]** both say only "divided to 67 (max)"; no unit (km/h, mph, m/s) is stated | [R], [U] | **No physical unit — see §8** |

### 5.5 Rental counts

| Column | Meaning | Units / encoding | Source | Status |
|---|---|---|---|---|
| `casual` | Count of casual users | Integer count per day | [R] "count of casual users" | Documented (see §9) |
| `registered` | Count of registered users | Integer count per day | [R] "count of registered users" | Documented (see §9) |
| `cnt` | Total rentals | Integer count per day; **equals `casual + registered`** | [R] "count of total rental bikes including both casual and registered"; [V] identity holds in all 731 rows | Documented and verified |

### 5.6 Not present in this file

| Column | Why absent |
|---|---|
| `hr` | Documented as available only in `hour.csv`. Because this project uses `day.csv`, hour of day is **not available**. |

## 6. Weather categories, with the original descriptions

The descriptions below are reproduced **verbatim from the local `Readme.txt`**,
including its punctuation and its apparent typo "Ice Pallets" (elsewhere usually
"Ice Pellets"). They are the source's own wording and are not editorialised,
shortened or paraphrased. Tables in this project refer to these as
**category 1**, **category 2**, etc., rather than substituting a summary such as
"clear" or "rainy", because each category bundles several conditions.

| Category | Description, verbatim from `Readme.txt` | Days observed in `day.csv` | Usable? |
|---|---|---|---|
| **Category 1** | Clear, Few clouds, Partly cloudy, Partly cloudy | 463 | Yes |
| **Category 2** | Mist + Cloudy, Mist + Broken clouds, Mist + Few clouds, Mist | 247 | Yes |
| **Category 3** | Light Snow, Light Rain + Thunderstorm + Scattered clouds, Light Rain + Scattered clouds | 21 | Yes, but very small |
| **Category 4** | Heavy Rain + Ice Pallets + Thunderstorm + Mist, Snow + Fog | **0** | **No — never observed** |

Counts from `results/data_audit.md` (script `src/00_audit.py`); they sum to 731.

Notes on reading this table:

- The four categories are **not an evenly spaced scale**. Nothing documents the
  distance between category 1 and category 2, so they must not be treated as a
  numeric variable.
- "Partly cloudy" appears twice in the category 1 description. This is exactly as
  written in the source; it is not a transcription error introduced here.
- **Category 4 has no observations.** No mean, trend or contrast involving
  category 4 can be estimated from this file. Reporting it as zero rentals would
  be wrong; it has no data, not a value of zero.
- Category 3 covers several different conditions (light snow, light rain with
  thunderstorm, light rain) under one code. A mean for category 3 averages over
  those conditions, and the file cannot separate them.

## 7. Documented facts versus uncertainties

### 7.1 `season` — the two sources disagree

- **Local `Readme.txt`:** `1:springer, 2:summer, 3:fall, 4:winter`.
- **Upstream UCI page (fetched 2026-12-02):** `1:winter, 2:spring, 3:summer, 4:fall`.
- **What the dates in `day.csv` show** [V]: category 1 covers 1 January–20 March and
  21 December–31 December (181 days in total); 2 covers 21 March–20 June; 3 covers
  21 June–22 September; 4 covers 23 September–20 December.

The dates agree with the **upstream** labels, in which 1 is winter. The local
README is therefore the outlier and appears to be an older documentation copy.

**This is unresolved.** It is not this project's place to relabel the source's own
data, so `season` labels are not used in any result, and the field should be
treated as carrying an unresolved label conflict. (Seasonal work in this project
uses `mnth` instead.)

### 7.2 `weekday` — encoding is inferred

`Readme.txt` says only "day of the week". No mapping from the integers to day names
is given anywhere in the source documentation.

**[I]** The values are consistent with 0 = Sunday … 6 = Saturday: `(ISO weekday + 1)
mod 7` reproduces the column exactly, with 0 mismatches across all 731 days
(`results/data_audit.md`). This is strong evidence but it is an inference, not a
documented fact. Any table naming days of the week should say the labels are
inferred.

### 7.3 `holiday` — narrow, jurisdiction-specific definition

The definition comes from the District of Columbia government holiday schedule
[U]. It is therefore **not** a general "public holiday" flag and not applicable
outside that jurisdiction. [V] 21 days are flagged, all on weekdays, 15 of them
Mondays, none at a weekend. This matters for modelling because `holiday` overlaps
heavily with day-of-week.

### 7.4 `workingday` — documented, and verified consistent

The rule in `Readme.txt` is explicit: 1 if the day is neither a weekend nor a
holiday, otherwise 0. [V] No row contradicts it: there are no weekend/holiday days
marked 1, and no non-holiday weekdays marked 0.

Note that `workingday` is **derived** from `weekday` and `holiday`. Using all three
in one model would be redundant, and this project does not.

### 7.5 Definitions the documentation does not give

- Whether `casual`/`registered` count **rentals** or **distinct people** is not
  stated — see §9.
- The physical units of `hum` and `windspeed` — see §8.
- The mapping of `weekday` integers to day names — see §7.2.
- What "feeling temperature" (`atemp`) is computed from (wind chill? heat index?
  apparent temperature formula?) is not stated.
- How the daily weather record was derived from the original source
  (`freemeteo.com`) — e.g. whether it is a daily mean, a reading at a fixed hour,
  or a summary — is not stated.

## 8. What "normalized" means here — and what it does not license

`temp`, `atemp`, `hum` and `windspeed` are **not** in physical units. They are
rescaled values, roughly between 0 and 1.

**How the sources describe it**

| Column | Local `Readme.txt` [R] | Upstream UCI page [U] |
|---|---|---|
| `temp` | "Normalized temperature in Celsius. The values are divided to 41 (max)" | `(t - t_min)/(t_max - t_min)`, `t_min=-8`, `t_max=+39`, "only in hourly scale" |
| `atemp` | "Normalized feeling temperature in Celsius. The values are divided to 50 (max)" | `(t - t_min)/(t_max - t_min)`, `t_min=-16`, `t_max=+50`, "only in hourly scale" |
| `hum` | "Normalized humidity. The values are divided to 100 (max)" | Same wording |
| `windspeed` | "Normalized wind speed. The values are divided to 67 (max)" | Same wording |

**Observed ranges in this file** [V] — reported as raw rescaled values only:

| Column | Minimum | Maximum |
|---|---|---|
| `temp` | 0.0591304 | 0.861667 |
| `atemp` | 0.0790696 | 0.840896 |
| `hum` | 0.0 | 0.9725 |
| `windspeed` | 0.0223917 | 0.507463 |

**Rules this project follows**

1. **No conversion to Celsius, percent or wind units is performed anywhere.** The
   denominators above are described as *maxima of a rescaling*, not as unit
   conversions.
2. **Do not multiply a value by its divisor and call the result degrees Celsius.**
   For `temp`, "divided to 41 (max)" and `(t+8)/47` are different formulas and
   cannot both be right; multiplying by 41 and by 47 gives different answers, and
   neither is confirmed as the physical temperature.
3. **Do not report `hum` as a percentage.** "Divided to 100" is not a statement
   that the value is a percentage.
4. **Do not attach a speed unit to `windspeed`.** No unit is stated.
5. Values are reported as they appear in the file, and results are described in
   terms of the normalized value ("a 0.1 increase in normalized temperature"), not
   in physical units.
6. The upstream note "only in hourly scale" is ambiguous for a daily file: it may
   mean the formula was applied at hourly resolution before aggregation, or that it
   does not apply to daily values. **This is unresolved**, which is a further reason
   not to back-convert.

## 9. `casual`, `registered` and `cnt`

`cnt` is **not an independent measurement**: it is the sum of the two user-type
columns.

> `cnt` = `casual` + `registered`, for every row.

This was checked row by row [V]: **0 mismatches, maximum absolute difference 0**
across all 731 rows. The decomposition is exact and lossless.

Consequences that matter for analysis:

- The three columns contain only two independent pieces of information. Using
  `casual` or `registered` as a predictor of `cnt` would be circular.
- The README describes `casual`/`registered` as counts of **users** but `cnt` as a
  count of **rental bikes**. Whether a person making two trips in a day appears
  once or twice is **not documented**. Treat all three as **rental counts**, not
  unique people, and say so when interpreting.
- Observed ranges [V]: `casual` 2–3410, `registered` 20–6946, `cnt` 22–8714 per day.

## 10. Provenance, licence and download record

| Field | Value |
|---|---|
| Dataset | Bike Sharing |
| Creator | Hadi Fanaee-T (LIAAD / INESC Porto), University of Porto |
| Upstream page | <https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset> |
| DOI | <https://doi.org/10.24432/C5W894> |
| Donated upstream | 2013-12-19 |
| Underlying system | Capital Bikeshare, Washington D.C., USA, 2011–2012 |
| Rental data source (per `Readme.txt`) | <http://capitalbikeshare.com/system-data> |
| Weather data source (per `Readme.txt`) | <http://www.freemeteo.com> |
| **Obtained on (download date)** | **2026-12-02** |
| Basis for that date | File timestamps in `data/raw/` are `2026-12-02 19:34:49 +01:00`; no separate download log was supplied, so file mtime is the evidence |
| Access method | Files copied into the repository; not fetched by a script in this repo |
| Verified by | `src/00_audit.py`; hash in `results/raw_file_hash.txt` |

`data/raw/` is treated as immutable. Nothing in this project writes to it.

### Licence

**Creative Commons Attribution 4.0 International (CC BY 4.0)**, as stated on the
upstream UCI page (verified 2026-12-02):

> This dataset is licensed under a Creative Commons Attribution 4.0 International
> (CC BY 4.0) license. This allows for the sharing and adaptation of the datasets
> for any purpose, provided that the appropriate credit is given.

The shipped `Readme.txt` does **not** itself mention CC BY 4.0; it requires citation
of the associated paper. Both obligations are recorded here.

### Required attribution

- Fanaee-T, H. (2013). *Bike Sharing* [Dataset]. UCI Machine Learning Repository.
  <https://doi.org/10.24432/C5W894>. Licensed under CC BY 4.0.
- Fanaee-T, H., & Gama, J. (2013). Event labeling combining ensemble detectors and
  background knowledge. *Progress in Artificial Intelligence*, 1–15.
  <https://doi.org/10.1007/s13748-013-0040-3>

## 11. Summary of open issues

| Issue | Effect on this project |
|---|---|
| `season` labels conflict between local and upstream docs | `season` not used; `mnth` used instead |
| `weekday` mapping undocumented | Day names in results labelled as inferred |
| `temp`/`atemp` normalization described two ways | Left normalized; never converted |
| `hum`/`windspeed` units unstated | Left normalized; never converted |
| `casual`/`registered` = users or rentals? | Treated as rental counts, stated explicitly |
| Category 4 has no observations | Never estimated or reported as zero |
| Category 3 has only 21 days | Estimates reported with that limitation |
| `hour.csv` absent from `data/raw/` | No hourly analysis possible |

Minor upstream inconsistency, recorded for completeness: `Readme.txt` states
17,379 hourly records, while the UCI page lists 17,389 instances. This concerns
`hour.csv`, which this project does not use.

## 12. Reproducing the audit

```console
uv run python src/00_audit.py
```

Reads `data/raw/day.csv` in read-only mode and regenerates
`results/data_audit.md` and `results/raw_file_hash.txt`.
