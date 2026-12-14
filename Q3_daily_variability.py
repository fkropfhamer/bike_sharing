# /// script
# dependencies = [
#     "marimo>=0.25.2",
#     "matplotlib==3.11.2",
#     "pandas==3.1.0",
# ]
# ///

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Patch

    return Patch, Rectangle, mo, np, pd, plt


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
    return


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
    return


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
    return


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
    return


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
    return


@app.cell(disabled=True, hide_code=True)
def _(day_df, mo, np, plt):
    _work = day_df[day_df["workingday"] == 1]
    _nonwork = day_df[day_df["workingday"] == 0]

    _reg_w, _reg_nw = _work["registered"].mean(), _nonwork["registered"].mean()
    _cas_w, _cas_nw = _work["casual"].mean(), _nonwork["casual"].mean()

    _fig, (_ax1, _ax2) = plt.subplots(
        1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1, 1.25]}
    )

    # Left panel: Connected slope chart showing rider regime flip
    _x_pos = [0, 1]
    _ax1.plot(_x_pos, [_reg_w, _reg_nw], color="#4b78a8", linewidth=3, zorder=3)
    _ax1.plot(_x_pos, [_cas_w, _cas_nw], color="#d95f02", linewidth=3, zorder=3)

    _ax1.scatter(_x_pos, [_reg_w, _reg_nw], color="#4b78a8", s=110, zorder=4)
    _ax1.scatter(_x_pos, [_cas_w, _cas_nw], color="#d95f02", s=110, zorder=4)

    _ax1.text(
        -0.06, _reg_w, f"Registered\n{_reg_w:,.0f}",
        ha="right", va="center", fontsize=10.5, fontweight="bold", color="#4b78a8",
    )
    _ax1.text(
        1.06, _reg_nw, f"{_reg_nw:,.0f}\n(-{(_reg_w - _reg_nw) / _reg_w * 100:.0f}%)",
        ha="left", va="center", fontsize=10.5, fontweight="bold", color="#4b78a8",
    )

    _ax1.text(
        -0.06, _cas_w, f"Casual\n{_cas_w:,.0f}",
        ha="right", va="center", fontsize=10.5, fontweight="bold", color="#d95f02",
    )
    _ax1.text(
        1.06, _cas_nw, f"{_cas_nw:,.0f}\n(+{(_cas_nw - _cas_w) / _cas_w * 100:.0f}%)",
        ha="left", va="center", fontsize=10.5, fontweight="bold", color="#d95f02",
    )

    _ax1.set_xlim(-0.45, 1.45)
    _ax1.set_ylim(0, max(_reg_w, _reg_nw) * 1.18)
    _ax1.set_xticks([0, 1], labels=["Working Day", "Weekend / Holiday"])
    _ax1.set_ylabel("Mean Daily Rentals", fontsize=12, labelpad=10)
    _ax1.set_title("The Rider Regime Flip", fontsize=13.5, fontweight="bold", pad=14)
    _ax1.spines[["top", "right"]].set_visible(False)
    _ax1.tick_params(axis="both", labelsize=11)
    _ax1.grid(axis="y", color="gray", linestyle="--", linewidth=0.5, alpha=0.45)

    # Right panel: Smooth KDE density curves of total daily demand
    _grid = np.linspace(0, day_df["cnt"].max() * 1.05, 300)

    def _gaussian_kde(values, grid):
        _n = len(values)
        _bw = 1.06 * np.std(values, ddof=1) * (_n ** (-1 / 5))
        _diff = (grid[:, None] - values[None, :]) / _bw
        return np.mean(np.exp(-0.5 * _diff ** 2), axis=1) / (_bw * np.sqrt(2 * np.pi))

    _kde_w = _gaussian_kde(_work["cnt"].values, _grid)
    _kde_nw = _gaussian_kde(_nonwork["cnt"].values, _grid)

    _med_w = _work["cnt"].median()
    _med_nw = _nonwork["cnt"].median()

    _ax2.plot(_grid, _kde_w, color="#4b78a8", linewidth=2.5, label=f"Working Day (n={len(_work)})")
    _ax2.fill_between(_grid, _kde_w, color="#4b78a8", alpha=0.18)

    _ax2.plot(_grid, _kde_nw, color="#d95f02", linewidth=2.5, label=f"Weekend / Holiday (n={len(_nonwork)})")
    _ax2.fill_between(_grid, _kde_nw, color="#d95f02", alpha=0.18)

    _ax2.axvline(_med_w, color="#4b78a8", linestyle=":", linewidth=1.8)
    _ax2.axvline(_med_nw, color="#d95f02", linestyle=":", linewidth=1.8)

    _ax2.set_xlabel("Daily Total Bike Rentals", fontsize=12, labelpad=10)
    _ax2.set_ylabel("Density", fontsize=12, labelpad=10)
    _ax2.set_title("Total Daily Demand Distribution", fontsize=13.5, fontweight="bold", pad=14)
    _ax2.spines[["top", "right"]].set_visible(False)
    _ax2.tick_params(axis="both", labelsize=11)
    _ax2.set_yticks([])
    _ax2.legend(frameon=False, fontsize=10.5, loc="upper right")

    _fig.tight_layout(pad=2.2)
    plt.close(_fig)

    mo.vstack([
        mo.md(
            f"### Working Days vs. Weekends & Holidays\n"
            f"Total medians stay close (**{_med_w:,.0f}** vs. **{_med_nw:,.0f}**, right), "
            f"but rider roles flip (left): registered commuters drop while casual riders more than double—explaining "
            f"sharp weekend and holiday spikes."
        ),
        mo.center(_fig),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    To understand why two days with similar temperatures can still end up at very different rental levels, we split the dataset into working days versus weekends and holidays.

    Lets start with the density curves on the right, which show the distribution of total daily rentals. Both curves cover a very **similar range**, and their dashed median lines sit right next to each other. If you only looked at total rides, you might assume day type barely changes daily volume.

    However, the slope chart on the left uncovers a complete regime flip in rider composition. **On working days, registered users—mostly regular commuters—dominate the system, while casual ridership stays relatively low**. **On weekends and holidays, that reverses: registered ridership drops noticeably, while casual ridership more than doubles**.

    Notice how the shapes of the density curves on the right reflect that shift too—working days cluster around steady commuter levels, whereas weekends and holidays spread out more broadly. Because leisure riders respond much more strongly to pleasant weather and city events than daily commuters do, this shift directly explains why warm holidays and Saturdays like July 4th and September 15th produce our sharpest upward spikes.
    """)
    return


@app.cell(hide_code=True)
def _(day_df, mo, plt):
    _r_temp = day_df["cnt"].corr(day_df["temp"])
    _r_atemp = day_df["cnt"].corr(day_df["atemp"])
    _r_hum = day_df["cnt"].corr(day_df["hum"])
    _r_wind = day_df["cnt"].corr(day_df["windspeed"])

    _temp_c = day_df["temp"] * 47 - 8
    _cnt = day_df["cnt"]

    _WEATHER_COLORS = {1: "#4b78a8", 2: "#d95f02", 3: "#1f2937"}
    _WEATHER_LABELS = {
        1: "1: Clear / Few Clouds",
        2: "2: Mist / Cloudy",
        3: "3: Light Snow / Rain",
    }

    _fig, _ax = plt.subplots(figsize=(12, 5.5))

    for _w in [1, 2, 3]:
        _mask = day_df["weathersit"] == _w
        _ax.scatter(
            _temp_c[_mask],
            _cnt[_mask],
            color=_WEATHER_COLORS[_w],
            label=_WEATHER_LABELS[_w],
            alpha=0.68,
            edgecolors="white",
            linewidth=0.5,
            s=48,
            zorder=3,
        )

    _min_row = day_df.loc[_cnt.idxmin()]
    _max_row = day_df.loc[_cnt.idxmax()]

    _min_date = _min_row["dteday"].strftime("%Y-%m-%d")
    _max_date = _max_row["dteday"].strftime("%Y-%m-%d")

    _min_temp_c = _min_row["temp"] * 47 - 8
    _max_temp_c = _max_row["temp"] * 47 - 8

    _ax.annotate(
        f"Lowest: {_min_date} ({int(_min_row['cnt'])} rides)",
        xy=(_min_temp_c, _min_row["cnt"]),
        xytext=(_min_temp_c + 2.5, _min_row["cnt"] + 900),
        arrowprops=dict(arrowstyle="->", color="#1f2937", lw=1.2),
        fontsize=10,
        fontweight="bold",
        color="#1f2937",
        zorder=4,
    )
    _ax.annotate(
        f"Highest: {_max_date} ({int(_max_row['cnt']):,} rides)",
        xy=(_max_temp_c, _max_row["cnt"]),
        xytext=(_max_temp_c - 13.5, _max_row["cnt"] - 350),
        arrowprops=dict(arrowstyle="->", color="#1f2937", lw=1.2),
        fontsize=10,
        fontweight="bold",
        color="#1f2937",
        zorder=4,
    )

    _ax.set_xlabel("Temperature [°C]", fontsize=12, labelpad=10)
    _ax.set_ylabel("Daily Total Bike Rentals", fontsize=12, labelpad=10)
    _ax.set_title(
        "Daily Rentals vs. Temperature & Weather (Bridge to Q4)",
        fontsize=14, fontweight="bold", pad=14,
    )
    _ax.spines[["top", "right"]].set_visible(False)
    _ax.tick_params(axis="both", labelsize=11)
    _ax.set_axisbelow(True)
    _ax.grid(color="gray", linestyle="--", linewidth=0.5, alpha=0.4)
    _ax.legend(frameon=False, fontsize=10.5, loc="upper left")
    _fig.tight_layout(pad=1.5)
    plt.close(_fig)

    mo.vstack([
        mo.md(
            f"### Pearson Correlation & Bridge to Q4\n"
            f"**Temperature (`temp`)** is the strongest linear driver ($r = {_r_temp:.2f}$; "
            f"`atemp` $r = {_r_atemp:.2f}$), while **windspeed** ($r = {_r_wind:.2f}$) and "
            f"**humidity** ($r = {_r_hum:.2f}$) show weak linear links. Severe weather (`weathersit = 3`) "
            f"pulls demand sharply downward—handing off directly to **Question 4**."
        ),
        mo.center(_fig),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Pearson Correlation & Key Takeaways

        We measured the **Pearson correlation coefficient ($r$)** between daily total bike rentals and the main continuous weather variables. **Temperature (`temp`)** shows a strong positive linear correlation of **$r = 0.63$** (`atemp` **$r = 0.63$**), driving much of the seasonal rise before flattening slightly above ~30 °C. Meanwhile, **windspeed** ($r = -0.23$) and **humidity** ($r = -0.10$) show weak linear correlations on their own, yet coloring by **weather situation (`weathersit`)** reveals clear vertical separation:

    1. **Clear / Few Clouds (`weathersit = 1`, blue):** Clusters along the upper edge of demand, including the all-time high on **Sep 15, 2012 (8,714 rentals)**.
    2. **Mist / Cloudy (`weathersit = 2`, orange):** Shifts lower across most temperature bands.
    3. **Light Snow / Rain (`weathersit = 3`, dark grey):** Drops sharply regardless of temperature, including **Oct 29, 2012 (22 rentals)** during Hurricane Sandy.

        Together, **year-over-year growth (2011 to 2012)**, **day type and rider mix**, and **asymmetric downward weather shocks** explain why wide vertical spread remains at similar temperatures.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Speaker Script: Pearson Correlation


        We measured the Pearson correlation coefficient ($r$) between daily total bike rentals and the main continuous weather variables in the dataset. First, temperature (`temp`) shows a strong positive linear correlation of $r = 0.63$, and feels-like temperature (`atemp`) tracks almost identically at $r = 0.63$. In practical terms, warmer temperatures explain a large share of the macro rise from winter lows into spring and summer peaks across the scatter plot. Notice also that at the very top end of temperature—around 30 degrees Celsius and above—the upward climb starts to level off slightly, suggesting that extreme heat stops adding extra demand once conditions become uncomfortable.

        By contrast, the other continuous weather variables show much weaker linear relationships on a daily aggregate level. Windspeed has a weak negative correlation of $r = -0.23$, and humidity sits at $r = -0.10$. Looking at those numbers in isolation, someone might assume weather beyond temperature barely matters—but plotting the points colored by categorical weather situation (`weathersit`) tells a very different story.

        Look at how the three weather categories separate vertically even at the exact same temperature:
    1. Clear and partly cloudy days (`weathersit = 1`, in blue) sit along the upper edge of the cloud, including our all-time peak on September 15, 2012, with 8,714 rentals at a mild, comfortable temperature.
    2. Mist and overcast days (`weathersit = 2`, in orange) shift noticeably lower across almost every temperature band.
    3. Light snow and rain days (`weathersit = 3`, in dark grey) sit near the bottom of the chart regardless of how warm the air is—including October 29, 2012, during Hurricane Sandy, where rentals collapsed to just 22 rides at around 9 degrees Celsius.

        This brings together everything we found in Question 3. First, year-over-year growth between 2011 and 2012 accounts for the wide vertical band of blue points at similar temperatures—2012 sits higher than 2011 across the entire temperature range. Second, day type and rider mix explain why warm weekends and holidays spike higher than weekdays. Third, downward shocks are asymmetric: bad weather causes sudden, steep drops, while upward peaks are bounded by system capacity and daylight.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Transition to Question 4

    We have mapped *how much* daily rentals vary and *which* days stand out as unusually quiet or busy—showing that temperature tracks closely with overall volume while extreme weather and special days create sharp departures. Next, **Ming** will take us deeper into **Question 4** to unpack how specific weather conditions shape rental demand.
    """)
    return


if __name__ == "__main__":
    app.run()
