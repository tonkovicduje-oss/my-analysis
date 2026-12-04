"""Step 06 - descriptive figures.

Draws a weather-category means chart and a daily rentals time series, using
numbers written to results/autonomous/ CSV files. Category 4 is shown as an
empty, annotated slot: n = 0, mean undefined (not zero).

Writes:
  results/autonomous/figures/weather_means.png
  results/autonomous/figures/daily_rentals.png
  results/autonomous/figures/plot_data_weather_means.csv
  results/autonomous/figures/plot_data_daily_rentals.csv
  results/autonomous/figures.md
"""

from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

import _common as c  # noqa: E402

BLUE = "#1f4e79"
GREY = "#8c8c8c"


def main() -> None:
    overwrite = c.overwrite_flag(sys.argv)
    c.ensure_dirs()

    # ---- weather means chart ---------------------------------------------
    pc = pd.read_csv(c.OUT / "primary_contrast.csv")
    cats = pc[pc["weathersit"].astype(str).isin(["1", "2", "3", "4"])].copy()
    cats["weathersit"] = cats["weathersit"].astype(int)
    cats = cats.sort_values("weathersit")

    plotdata = cats[["weathersit", "n", "mean_cnt", "note"]].copy()
    c.write_df(plotdata, "figures/plot_data_weather_means.csv", overwrite)

    obs = cats[cats["n"] > 0]
    fig, ax = plt.subplots(figsize=(7.5, 5))
    x = obs["weathersit"].astype(int) - 1
    ax.bar(x, obs["mean_cnt"], width=0.6, color=BLUE)
    for xi, m, n in zip(x, obs["mean_cnt"], obs["n"]):
        ax.text(xi, m + 120, f"{m:,.0f}", ha="center", va="bottom", fontsize=9)
        ax.text(xi, 120, f"n = {int(n)}", ha="center", va="bottom", fontsize=9, color="white")
    ax.axvspan(2.7, 3.3, color=GREY, alpha=0.15)
    ax.text(3.0, ax.get_ylim()[1] * 0.45,
            "Category 4\nn = 0\nmean undefined\n(not zero)",
            ha="center", va="center", fontsize=9, color="#333333")
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"Category {k}" for k in (1, 2, 3, 4)])
    ax.set_xlabel("Weather category (weathersit, categorical; not a scale)")
    ax.set_ylabel("Mean daily rentals (cnt, rentals per day)")
    ax.set_title("Mean daily rentals by observed weather category\nunadjusted means, 731 days, 2011-2012")
    ax.set_ylim(0, max(obs["mean_cnt"]) * 1.22)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(c.FIG / "weather_means.png", dpi=150)
    plt.close(fig)

    # ---- daily rentals time series ---------------------------------------
    d = pd.read_csv(c.RAW, parse_dates=["dteday"])[["dteday", "cnt", "weathersit"]]
    c.write_df(d, "figures/plot_data_daily_rentals.csv", overwrite)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(d["dteday"], d["cnt"], color=BLUE, linewidth=0.9)
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily rentals (cnt, rentals per day)")
    ax.set_title("Daily total rentals, 2011-01-01 to 2012-12-31 (n = 731 days)")
    ax.grid(alpha=0.25)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(c.FIG / "daily_rentals.png", dpi=150)
    plt.close(fig)

    L = [
        "# Figures - autonomous run",
        "",
        f"Produced by `src/autonomous/06_plots.py` at {c.utcnow()}.",
        "",
        "| File | Content | Numeric source |",
        "|---|---|---|",
        "| `figures/weather_means.png` | Unadjusted mean daily rentals by weather category; category 4 shown as n = 0 with an undefined mean | `figures/plot_data_weather_means.csv` (from `primary_contrast.csv`) |",
        "| `figures/daily_rentals.png` | Daily total rentals over 2011-2012 | `figures/plot_data_daily_rentals.csv` (from `data/raw/day.csv`) |",
        "| `figures/residuals_vs_fitted.png` | Residuals vs fitted values (step 03) | `coefficients.csv`, model refit in step 03 |",
        "| `figures/residuals_vs_date.png` | Residuals vs date (step 03) | `coefficients.csv`, model refit in step 03 |",
        "",
        "The weather-means chart plots unadjusted means only. It contains no",
        "confidence intervals and no adjusted estimates; the adjusted estimates are in",
        "`adjusted_model_autonomous.md`. Category 4 has no observations, so its slot is",
        "annotated as undefined rather than drawn at zero.",
        "",
    ]
    c.write_text("figures.md", "\n".join(L) + "\n", overwrite)

    print(f"means plotted={dict(zip(obs['weathersit'], obs['mean_cnt'].round(3)))} "
          f"n={dict(zip(obs['weathersit'], obs['n']))} series_rows={len(d)}")


if __name__ == "__main__":
    main()
