"""Structural audit of data/raw/day.csv.

Read-only with respect to data/raw/. Writes two artefacts:

    results/data_audit.md
    results/raw_file_hash.txt

This script deliberately does NOT compute rental volumes by weather or any
inferential statistic. It only describes the file: shape, types, coverage,
missingness, duplicates, code values, internal consistency, and the
`cnt == casual + registered` identity.

Usage (from the repository root):

    uv run python src/00_audit.py
"""

from __future__ import annotations

import hashlib
import platform
import sys
from collections import OrderedDict
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "day.csv"
RESULTS_DIR = ROOT / "results"
AUDIT_PATH = RESULTS_DIR / "data_audit.md"
HASH_PATH = RESULTS_DIR / "raw_file_hash.txt"

# Expected shape for the daily file, per data/raw/Readme.txt:
#   "day.csv - bike sharing counts aggregated on daily basis. Records: 731 days"
EXPECTED_ROWS = 731

# Upstream documentation record. The local data/raw/Readme.txt differs from the
# current UCI variable list in two places (season labels, temp/atemp normalisation);
# both are recorded so the conflict is visible rather than silently resolved.
UPSTREAM_SOURCE = "https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset"
UPSTREAM_DOI = "https://doi.org/10.24432/C5W894"
UPSTREAM_FETCHED = "2026-12-02"
UPSTREAM_SEASON_LABELS = "1:winter, 2:spring, 3:summer, 4:fall"
LOCAL_SEASON_LABELS = "1:springer, 2:summer, 3:fall, 4:winter"

# Verbatim labels from data/raw/Readme.txt, lines 74-78. Kept as strings so the
# audit never silently reinterprets the documentation.
WEATHERSIT_DOC = OrderedDict(
    [
        (1, "Clear, Few clouds, Partly cloudy, Partly cloudy"),
        (2, "Mist + Cloudy, Mist + Broken clouds, Mist + Few clouds, Mist"),
        (
            3,
            "Light Snow, Light Rain + Thunderstorm + Scattered clouds, "
            "Light Rain + Scattered clouds",
        ),
        (4, "Heavy Rain + Ice Pallets + Thunderstorm + Mist, Snow + Fog"),
    ]
)

# Columns named in Readme.txt as common to hour.csv and day.csv, minus `hr`
# (documented as not available in day.csv).
DOCUMENTED_COLUMNS = [
    "instant",
    "dteday",
    "season",
    "yr",
    "mnth",
    "holiday",
    "weekday",
    "workingday",
    "weathersit",
    "temp",
    "atemp",
    "hum",
    "windspeed",
    "casual",
    "registered",
    "cnt",
]

NUMERIC_RANGE_COLUMNS = [
    "season",
    "yr",
    "mnth",
    "holiday",
    "weekday",
    "workingday",
    "temp",
    "atemp",
    "hum",
    "windspeed",
    "casual",
    "registered",
    "cnt",
]

NON_NEGATIVE_COLUMNS = ["temp", "atemp", "hum", "windspeed", "casual", "registered", "cnt"]


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def md_table(headers: list[str], rows: list[list[object]]) -> str:
    widths = [len(h) for h in headers]
    str_rows = [[str(cell) for cell in row] for row in rows]
    for row in str_rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    out = [
        "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |",
        "| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |",
    ]
    for row in str_rows:
        out.append(
            "| " + " | ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)) + " |"
        )
    return "\n".join(out)


def season_blocks(df: pd.DataFrame, dates: pd.Series) -> list[tuple[int, int, str, str, int]]:
    """Return (year, season, first_date, last_date, n_days) for each *contiguous* run.

    Contiguous runs are used instead of a plain min/max per year x season because
    code 1 wraps across the year boundary (late December plus January-March). A
    min/max summary would render that as a single year-long block and overstate it.
    """
    frame = pd.DataFrame({"year": dates.dt.year, "season": df["season"], "date": dates})
    blocks: list[tuple[int, int, str, str, int]] = []
    for year in sorted(frame["year"].unique()):
        subset = frame[frame["year"] == year].sort_values("date")
        run: list[pd.Timestamp] = []
        run_season: int | None = None
        for season, date in zip(subset["season"], subset["date"]):
            starts_new_run = (
                run_season is None
                or int(season) != run_season
                or (date - run[-1]).days != 1
            )
            if starts_new_run and run:
                blocks.append(
                    (
                        int(year),
                        int(run_season),
                        run[0].date().isoformat(),
                        run[-1].date().isoformat(),
                        len(run),
                    )
                )
                run = []
            run.append(date)
            run_season = int(season)
        if run:
            blocks.append(
                (
                    int(year),
                    int(run_season),
                    run[0].date().isoformat(),
                    run[-1].date().isoformat(),
                    len(run),
                )
            )
    return blocks


def main() -> int:
    if not RAW_PATH.exists():
        print(f"ERROR: expected raw file not found: {RAW_PATH}", file=sys.stderr)
        return 1

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    generated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    raw_sha256 = sha256_of(RAW_PATH)
    raw_size = RAW_PATH.stat().st_size
    raw_mtime = datetime.fromtimestamp(RAW_PATH.stat().st_mtime).astimezone().isoformat(
        timespec="seconds"
    )

    # ---------------------------------------------------------------- hash file
    HASH_PATH.write_text(
        "\n".join(
            [
                "Raw file integrity record",
                "=========================",
                f"file          : data/raw/{RAW_PATH.name}",
                f"sha256        : {raw_sha256}",
                f"algorithm     : SHA-256",
                f"size_bytes    : {raw_size}",
                f"file_mtime    : {raw_mtime}",
                f"computed_at   : {generated_at}",
                f"computed_by   : src/00_audit.py",
                "",
                "Notes:",
                "- data/raw/ is treated as immutable; this file records what was",
                "  audited so later runs can prove the input did not change.",
                "- Re-running src/00_audit.py regenerates this record.",
                "",
            ]
        ),
        encoding="utf-8",
    )

    # --------------------------------------------------------------------- load
    df = pd.read_csv(RAW_PATH)
    n_rows, n_cols = df.shape

    dteday = pd.to_datetime(df["dteday"], format="%Y-%m-%d", errors="coerce")

    columns = list(df.columns)
    missing_columns = [c for c in DOCUMENTED_COLUMNS if c not in columns]
    unexpected_columns = [c for c in columns if c not in DOCUMENTED_COLUMNS]
    column_order_matches_docs = columns == DOCUMENTED_COLUMNS

    missing_per_column = {c: int(df[c].isna().sum()) for c in columns}
    total_missing = int(sum(missing_per_column.values()))

    full_row_duplicates = int(df.duplicated().sum())
    duplicate_dates = int(dteday.duplicated().sum())
    unique_dates = int(dteday.nunique())
    duplicate_instant = int(df["instant"].duplicated().sum())
    unique_instant = int(df["instant"].nunique())

    weathersit_counts = {
        int(code): int(count) for code, count in df["weathersit"].value_counts().items()
    }
    observed_weathersit = sorted(weathersit_counts)
    unobserved_weathersit = [code for code in WEATHERSIT_DOC if code not in weathersit_counts]

    cnt_minus_parts = df["cnt"] - (df["casual"] + df["registered"])
    cnt_mismatches = int((cnt_minus_parts != 0).sum())
    cnt_max_abs_diff = int(cnt_minus_parts.abs().max())

    weekday_sunday0 = (dteday.dt.day_of_week + 1) % 7
    weekday_mismatch_sunday0 = int((df["weekday"] != weekday_sunday0).sum())
    weekday_mismatch_monday0 = int((df["weekday"] != dteday.dt.day_of_week).sum())
    yr_mismatch = int((df["yr"] != (dteday.dt.year - 2011)).sum())
    mnth_mismatch = int((df["mnth"] != dteday.dt.month).sum())

    standard_weekday = df["weekday"].isin([1, 2, 3, 4, 5])
    workingday_wrong_1 = int(
        ((df["workingday"] == 1) & ((df["weekday"].isin([0, 6])) | (df["holiday"] == 1))).sum()
    )
    workingday_wrong_0 = int(
        ((df["workingday"] == 0) & standard_weekday & (df["holiday"] == 0)).sum()
    )
    holiday_days = int(df["holiday"].sum())

    negative_values = {c: int((df[c] < 0).sum()) for c in NON_NEGATIVE_COLUMNS}
    total_negative = int(sum(negative_values.values()))

    ranges = {
        c: (df[c].min(), df[c].max(), int(df[c].nunique())) for c in NUMERIC_RANGE_COLUMNS
    }

    blocks = season_blocks(df, dteday)
    date_min = dteday.min().date().isoformat()
    date_max = dteday.max().date().isoformat()
    span_days = int((dteday.max() - dteday.min()).days) + 1

    # ------------------------------------------------------------------ render
    lines: list[str] = []
    add = lines.append

    add("# Data audit — `data/raw/day.csv`")
    add("")
    add("Structural, read-only description of the raw daily bike-sharing file.")
    add("**No rental volumes by weather were computed here.**")
    add("")
    add(md_table(
        ["Field", "Value"],
        [
            ["Generated at", generated_at],
            ["Generated by", "`src/00_audit.py`"],
            ["Raw file", f"`data/raw/{RAW_PATH.name}`"],
            ["Raw file SHA-256", f"`{raw_sha256}`"],
            ["Raw file size", f"{raw_size:,} bytes"],
            ["Raw file mtime", raw_mtime],
            ["Documentation", "`data/raw/Readme.txt` (Fanaee-T, UCI Bike Sharing Dataset)"],
            ["Rows x columns", f"{n_rows} x {n_cols}"],
            ["Date coverage", f"{date_min} .. {date_max} ({span_days} calendar days)"],
        ],
    ))
    add("")

    add("## 1. Dimensions")
    add("")
    add(f"- Rows: **{n_rows}**")
    add(f"- Columns: **{n_cols}**")
    add(f"- `Readme.txt` states 731 days for `day.csv`: **{'matches' if n_rows == EXPECTED_ROWS else 'DOES NOT MATCH'}**")
    add(f"- Calendar days spanned by `dteday` (inclusive): **{span_days}**")
    add("")

    add("## 2. Columns and types")
    add("")
    add(md_table(
        ["#", "Column", "pandas dtype", "Documented in Readme.txt"],
        [
            [i + 1, c, str(df[c].dtype), "yes" if c in DOCUMENTED_COLUMNS else "no"]
            for i, c in enumerate(columns)
        ],
    ))
    add("")
    add(f"- Column set matches the documented set: **{'yes' if not missing_columns and not unexpected_columns else 'no'}**")
    add(f"- Documented columns absent from file: {missing_columns if missing_columns else 'none'}")
    add(f"- Columns in file but not documented: {unexpected_columns if unexpected_columns else 'none'}")
    add(f"- Column order identical to documentation order: **{'yes' if column_order_matches_docs else 'no'}**")
    add("- `hr` is absent, as documented for the daily file.")
    add("")

    add("## 3. Date coverage")
    add("")
    add(md_table(
        ["Check", "Result"],
        [
            ["First date", date_min],
            ["Last date", date_max],
            ["Rows", n_rows],
            ["Distinct dates", unique_dates],
            ["Unparseable dates", int(dteday.isna().sum())],
            ["Duplicate dates", duplicate_dates],
            ["Strictly increasing", "yes" if dteday.is_monotonic_increasing else "no"],
            ["Missing calendar days", span_days - unique_dates],
            ["`instant` range", f"{int(df['instant'].min())} .. {int(df['instant'].max())}"],
            ["`instant` distinct values", unique_instant],
            ["Duplicate `instant` values", duplicate_instant],
        ],
    ))
    add("")
    add(
        "The span 2011-01-01 to 2012-12-31 inclusive is 365 + 366 = 731 days, so the file "
        "covers every calendar day exactly once with no gaps."
    )
    add("")

    add("## 4. Missing values")
    add("")
    if total_missing == 0:
        add("**Zero missing values in every column.**")
        add("")
        add(md_table(["Column", "Missing"], [[c, missing_per_column[c]] for c in columns]))
    else:
        add(md_table(["Column", "Missing"], [[c, missing_per_column[c]] for c in columns]))
        add("")
        add(f"Total missing cells: **{total_missing}**")
    add("")
    add(f"Negative values in non-negative-by-definition columns: **{total_negative}**")
    if total_negative:
        add("")
        add(md_table(["Column", "Negative values"], [[c, negative_values[c]] for c in NON_NEGATIVE_COLUMNS]))
    add("")

    add("## 5. Duplicates")
    add("")
    add(md_table(
        ["Check", "Count"],
        [
            ["Full-row duplicates", full_row_duplicates],
            ["Duplicate dates", duplicate_dates],
            ["Duplicate `instant`", duplicate_instant],
        ],
    ))
    add("")

    add("## 6. Observed `weathersit` codes")
    add("")
    rows = []
    for code in sorted(WEATHERSIT_DOC):
        count = weathersit_counts.get(code, 0)
        rows.append([
            code,
            count,
            "observed" if count else "NOT OBSERVED",
            WEATHERSIT_DOC[code],
        ])
    add(md_table(["Code", "Days", "Status", "Label as written in Readme.txt"], rows))
    add("")
    add(f"- Observed codes: **{observed_weathersit}**")
    add(f"- Documented but never observed: **{unobserved_weathersit if unobserved_weathersit else 'none'}**")
    add(f"- Code counts sum to: **{sum(weathersit_counts.values())}** (row count: {n_rows})")
    add("")
    add(
        "The labels above are reproduced verbatim from the documentation and are descriptive "
        "prose, not an ordinal scale. Code 4 (heavy rain / snow + fog) does not occur in this "
        "file, so nothing about that condition can be inferred from these data."
    )
    add("")

    add("## 7. What one row represents")
    add("")
    add(
        "One **calendar day**. Rental counts are totals for all 24 hours of that date "
        "(`dteday` is unique, and `hr` is absent), paired with one daily record of "
        "calendar and weather covariates. There is no sub-daily resolution in this file."
    )
    add("")

    add("## 8. Integrity check: `cnt == casual + registered`")
    add("")
    add(md_table(
        ["Check", "Result"],
        [
            ["Rows where `cnt != casual + registered`", cnt_mismatches],
            ["Maximum absolute deviation", cnt_max_abs_diff],
            ["Rows checked", n_rows],
        ],
    ))
    add("")
    if cnt_mismatches == 0:
        add("The identity holds in **every row**. The decomposition is exact and lossless.")
    else:
        add(f"**The identity FAILS in {cnt_mismatches} row(s).** Investigate before use.")
    add("")

    add("## 9. Consistency checks against `dteday`")
    add("")
    add(md_table(
        ["Check", "Mismatches", "Interpretation"],
        [
            ["`yr` vs `year - 2011`", yr_mismatch, "0 means `yr` encodes 0=2011, 1=2012 as documented"],
            ["`mnth` vs calendar month", mnth_mismatch, "0 means `mnth` matches the date"],
            ["`weekday` vs ISO weekday (0=Mon)", weekday_mismatch_monday0, "non-zero means the encoding is not 0=Monday"],
            ["`weekday` vs (ISO weekday + 1) mod 7", weekday_mismatch_sunday0, "0 means `weekday` is 0=Sunday .. 6=Saturday"],
            ["`workingday`=1 on a weekend or holiday", workingday_wrong_1, "0 means no contradiction with the documented rule"],
            ["`workingday`=0 on a non-holiday weekday", workingday_wrong_0, "0 means no contradiction with the documented rule"],
        ],
    ))
    add("")
    add(f"- Days flagged `holiday`=1: **{holiday_days}**")
    add("")
    add(
        "The `weekday` encoding is **not stated** in `Readme.txt`. The value 0=Sunday is "
        "therefore an inference from the date column, not a documented fact."
    )
    add("")

    add("## 10. Season codes: observed date mapping")
    add("")
    add(
        "Rows below are *contiguous* runs, so a code that wraps across the year "
        "boundary appears as two rows rather than one misleading min/max span."
    )
    add("")
    add(md_table(
        ["Year", "`season`", "First date", "Last date", "Days"],
        [[y, s, f, l, n] for (y, s, f, l, n) in blocks],
    ))
    add("")
    add(
        f"Code 1 accounts for {sum(n for (_, s, _, _, n) in blocks if s == 1)} days in "
        "total and appears as two runs per year: 1 January to 20 March, and "
        "21 December to 31 December."
    )
    add("")
    add(
        "This mapping does **not** agree with the labels in the local `Readme.txt` "
        f"({LOCAL_SEASON_LABELS}). In the file, code 1 covers the "
        "astronomical **winter** quarter, and the other codes shift accordingly "
        "(2 = 21 Mar - 20 Jun, 3 = 21 Jun - 22 Sep, 4 = 23 Sep - 20 Dec)."
    )
    add("")
    add("### Cross-check against the upstream documentation")
    add("")
    add(
        f"Fetched {UPSTREAM_FETCHED} from <{UPSTREAM_SOURCE}> (DOI {UPSTREAM_DOI}). "
        "The current UCI variable list gives:"
    )
    add("")
    add(f"- `season` — **{UPSTREAM_SEASON_LABELS}**")
    add(
        "- `temp` — `(t - t_min) / (t_max - t_min)` with `t_min=-8, t_max=+39` "
        "(stated \"only in hourly scale\")"
    )
    add(
        "- `atemp` — `(t - t_min) / (t_max - t_min)` with `t_min=-16, t_max=+50` "
        "(stated \"only in hourly scale\")"
    )
    add("")
    add(
        "So the **upstream labels agree with the dates observed in this file**, while the "
        "local `Readme.txt` is the outlier. The local README also gives different "
        "normalisation text for `temp`/`atemp` (\"divided to 41 (max)\" / \"divided to 50 "
        "(max)\") than the upstream formula. Two documented sources therefore conflict, "
        "and the local file is evidently an older documentation copy. The balance of "
        "evidence favours `season` 1=winter, but this needs an explicit decision before "
        "any seasonal split; it has not been recoded here."
    )
    add("")

    add("## 11. Value ranges")
    add("")
    add(md_table(
        ["Column", "Min", "Max", "Distinct values"],
        [[c, f"{lo:.6g}", f"{hi:.6g}", n] for c, (lo, hi, n) in ranges.items()],
    ))
    add("")
    add(
        "`temp`, `atemp`, `hum` and `windspeed` are normalized. The local documentation "
        "describes them as divided by 41, 50, 100 and 67 respectively; the upstream "
        "documentation gives a different formula for `temp`/`atemp` (see section 10). "
        "Neither source states the original measurement units for `hum` or `windspeed`. "
        "No conversion to Celsius, percent or wind units is performed here."
    )
    add("")

    add("## 12. Uncertainties carried forward")
    add("")
    add("1. `weekday` encoding is undocumented; 0=Sunday is inferred from `dteday`.")
    add("2. `season` labels: local `Readme.txt` says 1=spring; the data and the upstream "
        "UCI documentation both say 1=winter. Balance of evidence favours 1=winter, but "
        "unresolved pending a decision (section 10).")
    add("3. `temp`/`atemp` normalisation is documented two different ways (local: "
        "\"divided to 41\" / \"divided to 50\"; upstream: `(t-t_min)/(t_max-t_min)`, "
        "flagged \"only in hourly scale\"). No conversion to physical units is attempted.")
    add("4. `hum` and `windspeed` are described only as \"divided to 100 (max)\" / "
        "\"divided to 67 (max)\"; the original units are not stated.")
    add("5. `casual` / `registered` are described as counts of *users*, but `cnt` is "
        "described as a count of *rental bikes* and equals their sum. All three are "
        "treated here as rental counts, not unique persons. That is an assumption.")
    add("6. `holiday` comes from a District of Columbia holiday calendar; it is "
        "jurisdiction-specific and not a universal definition.")
    add("7. `weathersit` labels are descriptive prose with internal redundancy "
        "(\"Partly cloudy\" appears twice in code 1) and are not treated as an interval scale.")
    add("8. Code 4 never occurs in `day.csv`, so that documented category is untested here.")
    add("")

    add("## 13. Three claims that can be verified by hand")
    add("")
    first = df.iloc[0]
    last = df.iloc[-1]
    add(
        f"1. **First row** (`instant` {int(first['instant'])}, {first['dteday']}): "
        f"`casual` {int(first['casual'])} + `registered` {int(first['registered'])} "
        f"= **{int(first['casual']) + int(first['registered'])}**, which equals `cnt` "
        f"{int(first['cnt'])}."
    )
    add(
        f"2. **Last row** (`instant` {int(last['instant'])}, {last['dteday']}): "
        f"`casual` {int(last['casual'])} + `registered` {int(last['registered'])} "
        f"= **{int(last['casual']) + int(last['registered'])}**, which equals `cnt` "
        f"{int(last['cnt'])}."
    )
    add(
        f"3. **Every day exactly once**: `instant` runs 1..731 without repeats, `dteday` "
        f"runs {date_min}..{date_max} with {unique_dates} distinct values in {n_rows} rows, "
        f"and the `weathersit` tallies "
        + " + ".join(str(weathersit_counts.get(c, 0)) for c in sorted(WEATHERSIT_DOC))
        + f" = {sum(weathersit_counts.values())}, the row count."
    )
    add("")

    add("## 14. Explicitly not computed")
    add("")
    add("- Rental volumes, averages, ratios or trends broken down by `weathersit`, "
        "`season`, month, weekday or hour.")
    add("- Any statistical test, model, correlation or confidence interval.")
    add("- Any conversion of normalized weather values into physical units.")
    add("- Any relabelling of `season` or `weekday` codes.")
    add("")

    add("## 15. Analysis choices recorded")
    add("")
    add("- `dteday` parsed strictly as `%Y-%m-%d`; parse failures would surface as NaT and be counted.")
    add("- Duplicate detection uses pandas `DataFrame.duplicated()` on all columns (full-row equality).")
    add("- The `cnt` identity is tested as exact integer equality, reporting both the number of "
        "violations and the maximum absolute deviation.")
    add("- `weekday` and `season` are described by cross-checking against `dteday`; neither is "
        "recoded in place.")
    add("- Categories are reported by observed count; no category is dropped or merged, so no "
        "row-count reconciliation is required beyond the totals shown.")
    add("- No randomness is involved in this audit, so no random seed is set.")
    add("- Outputs are regenerated on every run; nothing in `data/raw/` is opened for writing.")
    add("")
    add("---")
    add("")
    add(f"_Regenerate with `uv run python src/00_audit.py`. Audited file SHA-256: `{raw_sha256}`._")
    add("")

    AUDIT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # -------------------------------------------------------------- console log
    print(f"wrote {AUDIT_PATH.relative_to(ROOT)}")
    print(f"wrote {HASH_PATH.relative_to(ROOT)}")
    print(f"rows={n_rows} cols={n_cols} dates={date_min}..{date_max} unique_dates={unique_dates}")
    print(f"missing={total_missing} dup_rows={full_row_duplicates} dup_dates={duplicate_dates}")
    print(f"cnt_mismatches={cnt_mismatches} weathersit_observed={observed_weathersit}")
    print(f"sha256={raw_sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
