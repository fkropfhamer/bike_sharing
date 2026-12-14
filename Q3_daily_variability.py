# /// script
# dependencies = [
#     "marimo>=0.25.2",
#     "matplotlib==3.11.2",
#     "pandas==3.1.0",
# ]
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    layout_file="layouts/Q3_daily_variability.slides.json",
)


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Patch

    return Patch, Rectangle, mo, pd, plt


@app.cell(hide_code=True)
def _(pd):
    day_df = pd.read_csv("day.csv")
    day_df["dteday"] = pd.to_datetime(day_df["dteday"])
    return (day_df,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Question 3: Daily Rental Variability & Extreme Days

    Evaluating daily demand consistency and extreme days across **731 records** (`day.csv`, 2011–2012) via seasonal calendars, conditional distributions, rider regimes, and temperature correlation.
    """)


@app.cell(hide_code=True)
def _(day_df, mo, pd):
    _season_names = {1: "1: Winter", 2: "2: Spring", 3: "3: Summer", 4: "4: Fall"}

    def _summarize(series):
        _mean = series.mean()
        _std = series.std()
        _q25, _med, _q75 = series.quantile([0.25, 0.50, 0.75])
        return pd.Series({
            "Days (n)": int(series.count()),
            "Mean": round(_mean, 1),
            "SD": round(_std, 1),
            "CV (SD/Mean)": round(_std / _mean, 2),
            "Median": round(_med, 1),
            "IQR": round(_q75 - _q25, 1),
            "Min": int(series.min()),
            "Max": int(series.max()),
        })

    _seasonal_stats = (
        day_df.assign(Season=day_df["season"].map(_season_names))
        .groupby("Season")["cnt"]
        .apply(_summarize)
        .unstack()
        .reset_index()
    )

    _overall_mean = day_df["cnt"].mean()
    _overall_sd = day_df["cnt"].std()
    _overall_cv = _overall_sd / _overall_mean
    _overall_med = day_df["cnt"].median()
    _overall_iqr = day_df["cnt"].quantile(0.75) - day_df["cnt"].quantile(0.25)

    mo.vstack([
        mo.md(
            f"### Overall & Seasonal Spread\n"
            f"Across all 731 days, daily rentals average **{_overall_mean:,.1f}** "
            f"(SD = **{_overall_sd:,.1f}**, CV = **{_overall_cv:.2f}**), with a median of "
            f"**{_overall_med:,.1f}** and an IQR of **{_overall_iqr:,.1f}**."
        ),
        mo.ui.table(_seasonal_stats, selection=None),
    ])


@app.cell(hide_code=True)
def _(mo):
    year_selector = mo.ui.dropdown(
        options={
            "Both Years (2011 & 2012)": None,
            "2011 Only": 0,
            "2012 Only": 1,
        },
        value="2012 Only",
        label="Select year:",
    )
    year_selector
    return (year_selector,)


@app.cell(hide_code=True)
def _(Patch, Rectangle, day_df, mo, plt, year_selector):
    from matplotlib.lines import Line2D

    _MONTHS = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]

    _year = year_selector.value
    _data = day_df if _year is None else day_df[day_df["yr"] == _year]

    _day_of_month = _data["dteday"].dt.day
    _avg_rentals = (
        _data.groupby(["mnth", _day_of_month])["cnt"]
        .mean()
        .unstack()
        .reindex(index=range(1, 13), columns=range(1, 32))
    )

    _cmap = plt.get_cmap("cividis").copy()
    _cmap.set_bad("#eeeeee")

    _fig, _ax = plt.subplots(figsize=(16, 5.5))
    _image = _ax.imshow(_avg_rentals, cmap=_cmap, aspect="auto")

    _ax.set_xticks(range(31), labels=range(1, 32))
    _ax.set_yticks(range(12), labels=_MONTHS)
    _ax.set_xlabel("Day of Month", fontsize=12, labelpad=10)
    _ax.set_ylabel("Month", fontsize=12, labelpad=10)
    _ax.set_title("Daily Rental Intensity by Month and Day", fontsize=15, fontweight="bold", pad=32)
    _ax.tick_params(axis="both", labelsize=11)
    _ax.spines[:].set_visible(False)

    _ax.set_xticks([x - 0.5 for x in range(32)], minor=True)
    _ax.set_yticks([y - 0.5 for y in range(13)], minor=True)
    _ax.grid(which="minor", color="white", linewidth=1)
    _ax.tick_params(which="both", length=0)

    # Mark all official holidays (holiday == 1) with a crisp white-outlined dot
    _holidays = _data[_data["holiday"] == 1]
    _ax.scatter(
        _holidays["dteday"].dt.day - 1,
        _holidays["mnth"] - 1,
        s=42,
        facecolor="white",
        edgecolor="#1f2937",
        linewidth=1.2,
        zorder=6,
    )

    if _year == 0:
        _highlights = [
            (1, 27, "quiet"),   # 2011 Low: Post-snowstorm freeze (431)
            (7, 4, "busy"),     # 2011 High: July 4th casual surge (6,043)
        ]
    elif _year == 1:
        _highlights = [
            (10, 29, "quiet"),  # Hurricane Sandy (22)
            (4, 22, "quiet"),   # Spring Rainstorm (1,027)
            (9, 15, "busy"),    # Peak Saturday (8,714)
            (3, 23, "busy"),    # Cherry Blossom Spike (8,362)
        ]
    else:
        _highlights = [
            (10, 29, "quiet"),  # Hurricane Sandy (22)
            (4, 22, "quiet"),   # Spring Rainstorm (1,027)
            (9, 15, "busy"),    # Peak Saturday (8,714)
            (3, 23, "busy"),    # Cherry Blossom Spike (8,362)
            (7, 4, "busy"),     # July 4th casual surge (2011 peak)
        ]

    _QUIET_COLOR = "#d95f02"
    _BUSY_COLOR = "#1b9e77"

    for _m, _d, _kind in _highlights:
        _color = _QUIET_COLOR if _kind == "quiet" else _BUSY_COLOR
        _rect = Rectangle(
            (_d - 1.5, _m - 1.5), 1, 1,
            fill=False, edgecolor=_color, linewidth=2.8, zorder=5,
        )
        _ax.add_patch(_rect)

    _legend_items = [
        Patch(
            facecolor="none", edgecolor=_QUIET_COLOR, linewidth=2.5,
            label="Unusually Quiet (Oct 29, Apr 22)" if _year != 0 else "Unusually Quiet (Jan 27)",
        ),
        Patch(
            facecolor="none", edgecolor=_BUSY_COLOR, linewidth=2.5,
            label="Unusually Busy (Sep 15, Mar 23, Jul 4)" if _year != 0 else "Unusually Busy (Jul 4)",
        ),
        Line2D(
            [0], [0], marker="o", color="none",
            markerfacecolor="white", markeredgecolor="#1f2937",
            markeredgewidth=1.2, markersize=6.5,
            label="Official Holiday (holiday = 1)",
        ),
    ]
    _ax.legend(
        handles=_legend_items, loc="upper center", bbox_to_anchor=(0.5, 1.12),
        ncol=3, frameon=False, fontsize=10.5,
    )

    _cbar = _fig.colorbar(_image, ax=_ax, pad=0.02)
    _cbar.set_label("Average Daily Rentals", fontsize=12, labelpad=12)
    _cbar.ax.tick_params(labelsize=11)
    plt.close(_fig)

    mo.vstack([
        mo.md(
            "### Calendar Heatmap: Seasonal Waves, Holidays & Single-Day Shocks\n"
            "Color encodes daily volume (`cividis`: navy = low, yellow = peak; grey = non-existent dates). "
            "White dots mark **official holidays**, and outlined tiles mark extreme anomalies."
        ),
        year_selector,
        mo.center(_fig),
    ])
    # april 22: minh`s turn to explain the cause for anormality


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Explaining Unusually Quiet and Busy Days

        A raw count only makes sense in context: 1,500 rentals is normal in January, but a major drop in July. Combining sudden color breaks in the heatmap with outliers beyond $1.5 \times \text{IQR}$ in the boxplots points to clear weather and event triggers:

    - **Unusually Quiet Days (Severe Weather Shocks):**
      - **Jan 27, 2011 (431 rentals):** Quietest day of 2011, following a snowstorm on **Jan 26 (`weathersit = 3`, 506 rentals)** with freezing temperatures and icy conditions.
      - **Oct 29, 2012 (22 rentals):** Dataset-wide low—an isolated dark tile in 2012 caused by **Hurricane Sandy** (`weathersit = 3`), with demand still suppressed on **Oct 30 (1,096 rentals)**.
      - **Apr 22, 2012 (1,027 rentals):** Sharp spring drop caused by heavy rain (`weathersit = 3`), more than 5,100 rentals below the surrounding 3-week median.
    - **Unusually Busy Days (Mild Weather, Holidays & Events):**
      - **Jul 4, 2011 (6,043 rentals):** Busiest day of 2011, where warm holiday weather pushed casual rides to over half of total volume (3,065 casual rentals).
      - **Sep 15, 2012 (8,714 rentals):** All-time high on a clear, mild Saturday (`weathersit = 1`) at peak 2012 system adoption.
      - **Mar 23, 2012 (8,362 rentals):** Largest positive spike relative to its season (+2,321 above the 3-week median), aligning with warm spring weather and D.C.'s **National Cherry Blossom Festival**.
    """)


@app.cell(hide_code=True)
def _(mo):
    group_dropdown = mo.ui.dropdown(
        options={
            "By Season": "season",
            "By Month": "mnth",
        },
        value="By Season",
        label="Group boxplots by:",
    )
    group_dropdown
    return (group_dropdown,)


@app.cell(hide_code=True)
def _(day_df, group_dropdown, mo, plt):
    _BOX_FILL = "#dbeafe"
    _BOX_EDGE = "#4b78a8"
    _WHISKER = "#64748b"
    _MEDIAN = "#1f2937"
    _MEAN = "#d95f02"
    _OUTLIER = "#94a3b8"

    _LABELS = {
        "season": ["Winter", "Spring", "Summer", "Fall"],
        "mnth": [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ],
    }

    _X_AXIS_TITLES = {
        "season": "Season",
        "mnth": "Month",
    }

    _TITLE_KEYS = {
        "season": "By Season",
        "mnth": "By Month",
    }

    _column = group_dropdown.value if group_dropdown.value in _LABELS else "season"
    _title_key = _TITLE_KEYS[_column]

    _rentals_by_group = [
        _group["cnt"].dropna().values
        for _, _group in day_df.groupby(_column)
    ]

    _fig, _ax = plt.subplots(figsize=(11, 5.5))
    _ax.boxplot(
        _rentals_by_group,
        tick_labels=_LABELS[_column],
        patch_artist=True,
        showmeans=True,
        boxprops=dict(facecolor=_BOX_FILL, edgecolor=_BOX_EDGE, linewidth=1.2),
        medianprops=dict(color=_MEDIAN, linewidth=2),
        meanprops=dict(
            marker="D", markerfacecolor=_MEAN,
            markeredgecolor="white", markersize=6.5,
        ),
        whiskerprops=dict(color=_WHISKER, linewidth=1.1),
        capprops=dict(color=_WHISKER, linewidth=1.1),
        flierprops=dict(
            marker="o", markerfacecolor=_OUTLIER,
            markeredgecolor="none", markersize=4.5, alpha=0.65,
        ),
    )

    _ax.set_xlabel(_X_AXIS_TITLES[_column], fontsize=12, labelpad=10)
    _ax.set_ylabel("Daily Total Bike Rentals", fontsize=12, labelpad=10)
    _ax.set_title(
        f"Rental Variability & Outliers ({_title_key})",
        fontsize=14, fontweight="bold", pad=14,
    )
    _ax.spines[["top", "right"]].set_visible(False)
    _ax.tick_params(axis="both", labelsize=11)
    _ax.set_axisbelow(True)
    _ax.grid(axis="y", color="gray", linestyle="--", linewidth=0.5, alpha=0.45)
    plt.close(_fig)

    mo.vstack([
        mo.md(
            "### Conditional Distributions & Outliers\n"
            "**Box** = IQR (middle 50%) · **Line** = median · **Orange diamond** = mean · "
            "**Dots** = outliers ($> 1.5 \\times \\text{IQR}$)."
        ),
        group_dropdown,
        mo.center(_fig),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To understand why two days with similar temperatures can still end up at very different rental levels, we split the dataset into working days versus weekends and holidays.

    Lets start with the density curves on the right, which show the distribution of total daily rentals. Both curves cover a very **similar range**, and their dashed median lines sit right next to each other. If you only looked at total rides, you might assume day type barely changes daily volume.

    However, the slope chart on the left uncovers a complete regime flip in rider composition. **On working days, registered users—mostly regular commuters—dominate the system, while casual ridership stays relatively low**. **On weekends and holidays, that reverses: registered ridership drops noticeably, while casual ridership more than doubles**.

    Notice how the shapes of the density curves on the right reflect that shift too—working days cluster around steady commuter levels, whereas weekends and holidays spread out more broadly. Because leisure riders respond much more strongly to pleasant weather and city events than daily commuters do, this shift directly explains why warm holidays and Saturdays like July 4th and September 15th produce our sharpest upward spikes.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Speaker Script: Temperature Correlation & Handoff to Minh
    > First is the **Pearson correlation coefficient**, which coes out to $r = 0.63$. In plain terms, it is the covariance between `temp_c` and `cnt` divided by the product of their standard deviations:

    $$r = \frac{\operatorname{cov}(\text{temp\_c}, \text{cnt})}{\operatorname{sd}(\text{temp\_c})\,\operatorname{sd}(\text{cnt})}$$

    > Second, because the scatter plot starts to flatten slightly above 30 °C—where extreme heat stops adding extra demand—we also computed the **Spearman rank correlation**, which comes out to $\rho = 0.62$. It applies the exact same formula to the **ranks** of `temp_c` and `cnt`:

    $$\rho = \frac{\operatorname{cov}(\operatorname{rank}(\text{temp\_c}), \operatorname{rank}(\text{cnt}))}{\operatorname{sd}(\operatorname{rank}(\text{temp\_c}))\,\operatorname{sd}(\operatorname{rank}(\text{cnt}))}$$

    > Rank correlation checks whether higher `temp_c` generally pairs with higher `cnt`—even if the curve bends slightly—without letting extreme days distort the number.

    > Seeing $r = 0.63$ and $\rho = 0.62$ sit nearly identically confirms that the temperature trend is strong and consistent. Notice, though, that wide vertical spread still remains at the same temperature—so I will now hand over to **Ming**, who will take this further and explain the other driving conditions.
    """)


if __name__ == "__main__":
    app.run()
