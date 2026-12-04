# /// script
# dependencies = [
#     "marimo>=0.25.2",
#     "matplotlib==3.11.2",
#     "pandas==3.1.0",
# ]
# ///

import marimo

__generated_with = "0.26.0"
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

    return mo, pd, plt


@app.cell(hide_code=True)
def _(pd):
    day_df = pd.read_csv("day.csv")
    day_df.head(350)
    # day_df.describe()
    #day_df.columns
    return (day_df,)


@app.cell(hide_code=True)
def _(pd):
    hour_df = pd.read_csv("hour.csv")
    hour_df.head(3500)
    hour_df.describe()
    #hour_df.columns
    return (hour_df,)


@app.cell
def _(hour_df, pd):
    # 1. Convert date column to datetime objects
    hour_df["dteday"] = pd.to_datetime(hour_df["dteday"])

    # 2. Quick statistical check on hourly counts
    hourly_stats = hour_df["cnt"].describe()

    hourly_stats


@app.cell(hide_code=True)
def _():
    # pivot = day_df.pivot_table(index="mnth", columns="weekday", values="cnt", aggfunc="mean")
    # print(pivot.head())

    # weathers = sorted(day_df['weathersit'].unique())
    # print(weathers)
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

    mo.vstack([
        mo.md("### Descriptive Statistics by Season\n"
              "Comparing parametric (**Mean, SD, CV**) and robust (**Median, IQR**) spread across seasons."),
        mo.ui.table(_seasonal_stats, selection=None),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The Calendar Heatmap: Visualizing Seasonal and Weekly Rhythms
    "To answer 'when is the system unusually quiet or busy?', we needed to compress 731 days of rental data into a single, intuitive snapshot without overwhelming the viewer with a wall of numbers. We designed this interactive calendar heatmap with months flowing naturally from left to right on the X-axis and days of the week on the Y-axis. This specific layout was chosen because it aligns with our natural mental model of a timeline, allowing the human eye to instantly process macro trends through color gradients. At a glance, the heatmap exposes the massive seasonal 'bell curve' of the dataset—highlighting a stark contrast between the low-volume winter months (January and February) and the highly active summer peak (May through September). Furthermore, by embedding an interactive toggle, we avoided chart clutter; reviewers can dynamically switch between 2011 and 2012 to instantly see how the entire system's volume scaled up year-over-year while preserving the exact same seasonal and weekly behavioral rhythms.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    By removing the raw numerical text and transitioning to a continuous Yellow-Green-Blue (YlGnBu) color palette, this day-of-the-month heatmap leverages the human eye's natural ability to instantly process intensity over reading numbers. The Y-axis maps the macro-level progression of the months, while the X-axis captures the granular daily rhythm from the 1st to the 31st. Lighter yellow tiles immediately flag unusually quiet days—exposing severe winter months or sudden mid-month weather disruptions—while deep blue tiles visually cluster to reveal the massive seasonal ridership wave during the summer and early fall. This minimalist design strips away cognitive clutter, allowing reviewers to intuitively spot structural calendar gaps (like the end of February) and specific anomalous dates, all while using the interactive toggle to see how these exact behavioral patterns scaled up between 2011 and 2012.
    """)


@app.cell(hide_code=True)
def _(mo):
    year_selector = mo.ui.dropdown(

        options={

            "Both Years (2011 & 2012)": None,   

            "2011 Only": 0,

            "2012 Only": 1,

        },

        value="Both Years (2011 & 2012)",

        label="Select year:"

    )



    # Standalone line so marimo displays it

    year_selector
    return (year_selector,)


@app.cell
def _():
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Calendar Heatmap: Daily Rental Intensity Across the Year

    To answer *when* the Capital Bikeshare system experiences unusually quiet or busy days, this heatmap compresses all 731 daily records into a $12 \times 31$ calendar grid.

    * **Layout & Design:** Months run top-to-bottom on the Y-axis while individual days of the month (1–31) run left-to-right on the X-axis. Thin white grid lines separate each date, and non-existent calendar dates (such as February 30 or April 31) are explicitly shaded in light grey (`#eeeeee`) so they are not mistaken for missing data.
    * **Color Encoding (`cividis`):** Raw numbers are omitted to reduce visual clutter. Instead, the perceptually uniform, colorblind-friendly `cividis` gradient maps volume intuitively—shifting from **deep navy blue** (low ridership) to **bright yellow** (peak ridership).
    * **Key Takeaways:**
      * **Macro Seasonality:** A clear bright band stretches from May through October, contrasting sharply with the dark blue winter troughs in January and February.
      * **Isolated Shocks:** Single dark tiles embedded inside bright summer/fall months immediately flag localized anomalies (such as severe storms like Hurricane Sandy on October 29, 2012, which dropped to just 22 rentals).
      * **Year-over-Year Growth:** Toggling the interactive dropdown between **2011 Only** and **2012 Only** reveals that overall ridership scaled up substantially in 2012 while preserving the exact same seasonal rhythm.
    """)


@app.cell(hide_code=True)
def _():
    # MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
    #           "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # # Filter by year (None means keep both years)
    # year = year_selector.value
    # data = day_df if year is None else day_df[day_df["yr"] == year]

    # # Average rentals for every (month, day-of-month) pair -> 12 x 31 grid
    # day_of_month = pd.to_datetime(data["dteday"]).dt.day
    # avg_rentals = (
    #     data.groupby(["mnth", day_of_month])["cnt"].mean()
    #         .unstack()
    #         .reindex(index=range(1, 13), columns=range(1, 32))
    # )

    # # Dates that don't exist (Feb 30, Apr 31...) show as light grey, not blank
    # #cmap = plt.get_cmap("YlGnBu").copy() # four current options are YlGnBu, viridis, cividis,  RdBu, coolwarm
    # cmap = plt.get_cmap("cividis").copy()
    # cmap.set_bad("#eeeeee") # for black 000000

    # fig, ax = plt.subplots(figsize=(18, 6))
    # image = ax.imshow(avg_rentals, cmap=cmap, aspect="auto")

    # ax.set_xticks(range(31), labels=range(1, 32))
    # ax.set_yticks(range(12), labels=MONTHS)
    # ax.set_title("Average Daily Rentals by Month and Day", fontsize = 15, pad=15)
    # ax.tick_params(axis="both", labelsize=12)
    # ax.spines[:].set_visible(False)

    # # Thin white lines between cells give it a calendar look
    # ax.set_xticks([x - 0.5 for x in range(32)], minor=True)
    # ax.set_yticks([y - 0.5 for y in range(13)], minor=True)
    # ax.grid(which="minor", color="white", linewidth=1)
    # ax.tick_params(which="both", length=0)

    # cbar = fig.colorbar(image, ax=ax, pad=0.02)
    # cbar.set_label("Average Daily Rentals", fontsize = 12, labelpad = 15)
    # cbar.ax.tick_params(labelsize = 12)
    # plt.close(fig)  # prevents the figure from rendering twice

    # mo.vstack([
    #     mo.md("### Calendar Heatmap (Day of the Month)\n"
    #           "The color gradient makes seasonal waves and sudden drops easy to spot at a glance."),
    #     year_selector,
    #     fig,
    # ])
    return


@app.cell(hide_code=True)
def _(mo):
    year_selector = mo.ui.dropdown(
        options={
            "Both Years (2011 & 2012)": None,
            "2011 Only": 0,
            "2012 Only": 1,
        },
        value="Both Years (2011 & 2012)",
        label="Select year:",
    )
    return (year_selector,)


@app.cell(hide_code=True)
def _(day_df, mo, pd, plt, year_selector):
    from matplotlib.patches import Rectangle as _Rectangle, Patch as _Patch

    _MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # Filter by year (None means keep both years)
    _year = year_selector.value
    _data = day_df if _year is None else day_df[day_df["yr"] == _year]

    # Average rentals for every (month, day-of-month) pair -> 12 x 31 grid
    _day_of_month = pd.to_datetime(_data["dteday"]).dt.day
    _avg_rentals = (
        _data.groupby(["mnth", _day_of_month])["cnt"].mean()
             .unstack()
             .reindex(index=range(1, 13), columns=range(1, 32))
    )

    _cmap = plt.get_cmap("cividis").copy()
    _cmap.set_bad("#eeeeee")

    _fig, _ax = plt.subplots(figsize=(18, 6))
    _image = _ax.imshow(_avg_rentals, cmap=_cmap, aspect="auto")

    _ax.set_xticks(range(31), labels=range(1, 32))
    _ax.set_yticks(range(12), labels=_MONTHS)
    _ax.set_title("Average Daily Rentals by Month and Day", fontsize=15, pad=28)
    _ax.tick_params(axis="both", labelsize=12)
    _ax.spines[:].set_visible(False)

    # Thin white lines between cells give it a calendar look
    _ax.set_xticks([x - 0.5 for x in range(32)], minor=True)
    _ax.set_yticks([y - 0.5 for y in range(13)], minor=True)
    _ax.grid(which="minor", color="white", linewidth=1)
    _ax.tick_params(which="both", length=0)

    # --- HIGHLIGHT SPECIFIC QUIET & BUSY DAYS ---
    if _year == 0:  # 2011 Only: highlight 2011 min & max dynamically
        _min_dt = pd.to_datetime(_data.loc[_data["cnt"].idxmin(), "dteday"])
        _max_dt = pd.to_datetime(_data.loc[_data["cnt"].idxmax(), "dteday"])
        _highlights = [
            (_min_dt.month, _min_dt.day, "quiet"),
            (_max_dt.month, _max_dt.day, "busy"),
        ]
    else:  # 2012 Only or Both Years: highlight the 4 key 2012 anomalies
        _highlights = [
            (10, 29, "quiet"),  # Hurricane Sandy (22 rentals)
            (4, 22, "quiet"),   # Spring Rainstorm (1,027 rentals)
            (9, 15, "busy"),    # Peak Saturday (8,714 rentals)
            (3, 23, "busy"),    # Cherry Blossom Spike (8,362 rentals)
        ]

    _QUIET_COLOR = "#ff3b30"  # bright red
    _BUSY_COLOR  = "#00c853"  # bright green

    for _m, _d, _kind in _highlights:
        _color = _QUIET_COLOR if _kind == "quiet" else _BUSY_COLOR
        _rect = _Rectangle(
            (_d - 1.5, _m - 1.5), 1, 1,
            fill=False, edgecolor=_color, linewidth=3, zorder=5
        )
        _ax.add_patch(_rect)

    # Legend above the plot
    _legend_items = [
        _Patch(facecolor="none", edgecolor=_QUIET_COLOR, linewidth=2.5,
               label="Unusually Quiet (Oct 29: Sandy, Apr 22: Storm)" if _year != 0 else "Quietest Day (2011)"),
        _Patch(facecolor="none", edgecolor=_BUSY_COLOR, linewidth=2.5,
               label="Unusually Busy (Sep 15: Peak, Mar 23: Cherry Blossom)" if _year != 0 else "Busiest Day (2011)"),
    ]
    _ax.legend(
        handles=_legend_items, loc="upper center", bbox_to_anchor=(0.5, 1.09),
        ncol=2, frameon=False, fontsize=11
    )

    _cbar = _fig.colorbar(_image, ax=_ax, pad=0.02)
    _cbar.set_label("Average Daily Rentals", fontsize=12, labelpad=15)
    _cbar.ax.tick_params(labelsize=12)
    plt.close(_fig)

    mo.vstack([
        mo.md("### Calendar Heatmap (Day of the Month)\n"
              "The color gradient makes seasonal waves easy to spot, while the **red** and **green** boxes "
              "pinpoint the most unusually quiet and busy days."),
        year_selector,
        _fig,
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Identifying Unusually Quiet and Busy Days

    Raw counts alone do not tell us if a day is unusual—1,500 rentals is normal in January, but a huge drop in July. Looking at sudden color breaks in the **Calendar Heatmap** alongside statistical outliers in the **Conditional Boxplots**, a clear pattern shows up:

    * **Unusually Quiet Days (Severe Weather):**
    * * **Jan 27, 2011 (431 rentals):** The quietest day of 2011, right after a major snowstorm on Jan 26 (`weathersit = 3`, 506 rentals) left freezing temperatures and icy roads.
      * **Oct 29, 2012 (22 rentals):** The quietest day in the entire dataset, showing up as a single dark tile in the 2012 heatmap. Hurricane Sandy (`weathersit = 3`) shut down Washington, D.C., and ridership stayed low the next day too (1,096 rentals on Oct 30).
      * **Apr 22, 2012 (1,027 rentals):** Dropped more than 5,100 rentals below the surrounding 3-week median because of a heavy spring rainstorm (`weathersit = 3`).


    * **Unusually Busy Days (Good Weather & Local Events):**
    *   * **Jul 4, 2011 (6,043 rentals):** The busiest day of 2011. Warm Independence Day weather pushed casual ridership to over half of all trips (3,065 casual rides).
      * **Sep 15, 2012 (8,714 rentals):** The busiest day on record—a clear, mild Saturday (`weathersit = 1`) during the peak of 2012's ridership growth.
      * **Mar 23, 2012 (8,362 rentals):** The biggest positive spike relative to its season (+2,321 above the 3-week median), driven by warm spring weather during D.C.’s National Cherry Blossom Festival.


    Overall, seasons explain the gradual shift between winter and summer, but sharp single-day drops are almost always caused by storms—while the biggest spikes happen when mild weather lines up with weekends, holidays, or major city events.
    """)


@app.cell(hide_code=True)
def _(mo):
    group_dropdown = mo.ui.dropdown(

        options={

            "By Month": "mnth",

            "By Season": "season",

            "By Day of the Week": "weekday",

        },

        value="By Day of the Week",

        label="Group boxplots by:",

    )

    group_dropdown
    return (group_dropdown,)


@app.cell(hide_code=True)
def _():
    """
    _LMU_GREEN = "#00883A"   # official LMU green

    _DARK_GREY = "#333333"


    # Tick labels for each grouping option

    _LABELS = {

        "mnth": ["Jan", "Feb", "Mar", "Apr", "May", "Jun",

                 "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],

        "season": ["Winter", "Spring", "Summer", "Fall"],

        "weekday": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],  # dataset: 0 = Sunday

    }


    _column = group_dropdown.value

    _rentals_by_group = [

        _group["cnt"].dropna().values

        for _, _group in day_df.groupby(_column)   # groups come out sorted

    ]


    _fig, _ax = plt.subplots(figsize=(9.5, 4.8))

    _ax.boxplot(

        _rentals_by_group,

        patch_artist=True,

        boxprops=dict(facecolor=_LMU_GREEN, alpha=0.75, edgecolor=_DARK_GREY),

        medianprops=dict(color="black", linewidth=2),

        whiskerprops=dict(color=_DARK_GREY),

        capprops=dict(color=_DARK_GREY),

        flierprops=dict(marker="D", markersize=5, markerfacecolor=_DARK_GREY,

                        markeredgecolor="white", alpha=0.8),

    )


    _ax.set_xticks(range(1, len(_rentals_by_group) + 1), labels=_LABELS[_column])

    _ax.set_ylabel("Daily Total Bike Rentals")

    _ax.set_title(

        f"Rental Variability & Outliers {group_dropdown.selected_key.lower()}",

        fontweight="bold", pad=12,

    )

    _ax.spines[["top", "right"]].set_visible(False)

    _ax.grid(axis="y", linestyle="--", alpha=0.4)

    plt.close(_fig)  # prevents the figure from rendering twice


    mo.vstack([

        mo.md("### Interactive Conditional Boxplots\n"

              "Use the dropdown to compare how rentals vary across groups. "

              "The dark diamonds are unusual days (beyond 1.5 × IQR from the box)."),

        group_dropdown,

        _fig,

    ])
    """


@app.cell(hide_code=True)
def _(day_df, group_dropdown, mo, plt):
    # Same palette as the yearly boxplot

    _BOX_FILL   = "#dbeafe"   # light blue

    _BOX_EDGE   = "#4b78a8"   # steel blue

    _WHISKER    = "#64748b"   # slate grey

    _MEDIAN     = "#1f2937"   # near-black

    _MEAN       = "#d95f02"   # orange

    _OUTLIER    = "#94a3b8"   # light slate


    # Tick labels for each grouping option

    _LABELS = {

        "mnth": ["Jan", "Feb", "Mar", "Apr", "May", "Jun",

                 "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],

        "season": ["Winter", "Spring", "Summer", "Fall"],

        "weekday": ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"],  # dataset: 0 = Sunday

    }


    _column = group_dropdown.value

    _rentals_by_group = [

        _group["cnt"].dropna().values

        for _, _group in day_df.groupby(_column)   # groups come out sorted

    ]


    _fig, _ax = plt.subplots(figsize=(12, 8))

    _ax.boxplot(

        _rentals_by_group,

        tick_labels=_LABELS[_column],

        patch_artist=True,

        showmeans=True,

        boxprops=dict(facecolor=_BOX_FILL, edgecolor=_BOX_EDGE),

        medianprops=dict(color=_MEDIAN, linewidth=2),

        meanprops=dict(marker="D", markerfacecolor=_MEAN,

                       markeredgecolor="white", markersize=7),

        whiskerprops=dict(color=_WHISKER),

        capprops=dict(color=_WHISKER),

        flierprops=dict(marker="o", markerfacecolor=_OUTLIER,

                        markeredgecolor="none", markersize=4, alpha=0.6),

    )


    _ax.set_ylabel("Daily Total Bike Rentals", fontsize=20, labelpad=20)
    _ax.set_xlabel("Weekdays", fontsize=20, labelpad=20)

    _ax.set_title(

        f"Rental Variability & Outliers {group_dropdown.selected_key.lower()}",

        fontsize = 30, pad=20,

    )

    _ax.spines[["top", "right"]].set_visible(False)
    _ax.tick_params(axis="both", labelsize=20)

    _ax.set_axisbelow(True)   # grid lines sit behind the boxes

    _ax.grid(color="gray", linestyle="--", linewidth=0.5)

    plt.close(_fig)  # prevents the figure from rendering twice


    mo.vstack([

        mo.md("### Interactive Conditional Boxplots\n"

              "Use the dropdown to compare how rentals vary across groups. "

              "The **orange diamond** is the mean, the **dark line** is the median, "

              "and the **grey dots** are unusual days (beyond 1.5 × IQR from the box)."),

        group_dropdown,

        mo.center(_fig),

    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    spring/summer q4
    """)


@app.cell(hide_code=True)
def _(day_df, mo, plt):
    # 1. Compute correlations with daily rentals
    _corr = day_df[["cnt", "temp", "atemp", "hum", "windspeed"]].corr()["cnt"].drop("cnt")

    # 2. Un-normalize temp back to Celsius for human readability (dataset max = 41°C)
    _temp_c = day_df["temp"] * 41

    _WEATHER_COLORS = {1: "#4b78a8", 2: "#d95f02", 3: "#1f2937"}
    _WEATHER_LABELS = {1: "Clear / Few Clouds", 2: "Mist / Cloudy", 3: "Light Snow / Rain"}

    _fig, _ax = plt.subplots(figsize=(11, 5.5))

    for _w in [1, 2, 3]:
        _mask = day_df["weathersit"] == _w
        _ax.scatter(
            _temp_c[_mask],
            day_df.loc[_mask, "cnt"],
            color=_WEATHER_COLORS[_w],
            label=_WEATHER_LABELS[_w],
            alpha=0.65,
            edgecolors="white",
            linewidth=0.5,
            s=45,
        )

    # Annotate the two most extreme days from Q3
    _min_row = day_df.loc[day_df["cnt"].idxmin()]
    _max_row = day_df.loc[day_df["cnt"].idxmax()]

    _ax.annotate(
        f"Quietest: {_min_row['dteday']} ({_min_row['cnt']} rentals)",
        xy=(_min_row["temp"] * 41, _min_row["cnt"]),
        xytext=(_min_row["temp"] * 41 + 3, _min_row["cnt"] + 700),
        arrowprops=dict(arrowstyle="->", color="#1f2937"),
        fontsize=10,
        fontweight="bold",
    )
    _ax.annotate(
        f"Busiest: {_max_row['dteday']} ({_max_row['cnt']:,} rentals)",
        xy=(_max_row["temp"] * 41, _max_row["cnt"]),
        xytext=(_max_row["temp"] * 41 - 12, _max_row["cnt"] - 300),
        arrowprops=dict(arrowstyle="->", color="#1f2937"),
        fontsize=10,
        fontweight="bold",
    )

    _ax.set_xlabel("Temperature [°C]", fontsize=12)
    _ax.set_ylabel("Daily Total Bike Rentals", fontsize=12)
    _ax.set_title("Bridging Q3 & Q4: Daily Rentals vs. Temperature & Weather", fontsize=14, fontweight="bold", pad=12)
    _ax.spines[["top", "right"]].set_visible(False)
    _ax.grid(color="gray", linestyle="--", linewidth=0.5, alpha=0.4)
    _ax.legend(title="Weather Situation", frameon=False)
    plt.close(_fig)

    mo.vstack([
        mo.md(
            f"### Correlation with Weather (Bridge to Q4)\n"
            f"* **Temperature (`temp`):** $r = {_corr['temp']:.2f}$ (strong positive — warmer days drive higher volume)\n"
            f"* **Windspeed (`windspeed`):** $r = {_corr['windspeed']:.2f}$ (weak negative)\n"
            f"* **Humidity (`hum`):** $r = {_corr['hum']:.2f}$ (very weak negative)\n\n"
        ),
        mo.center(_fig),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #Comment:
    Day of the week was already plotted in question 1. Season and month plots both look nice, whereby the season one is more important. Try to find more trends here.
    """)


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
