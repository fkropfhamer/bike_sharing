import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", layout_file="layouts/main.slides.json")


@app.cell
def _():
    import marimo as mo
    import numpy as np
    import pandas as pd
    import matplotlib.pyplot as plt
    from matplotlib.cm import ScalarMappable
    from matplotlib.colors import Normalize
    from matplotlib.lines import Line2D
    from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

    return (
        FancyBboxPatch,
        Line2D,
        Normalize,
        Patch,
        Rectangle,
        ScalarMappable,
        mo,
        np,
        pd,
        plt,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # What drives bike-sharing demand?

    Capital Bikeshare · Washington, D.C. · 2011–2012

    You’re running late for a lecture. It’s a **20-minute walk** and the next bus is **15 minutes away**.

    A shared bike is right in front of you. **Would you take it?**
    """)


@app.cell(hide_code=True)
def _(daily_growth, mean_daily, mo, slide_number):
    # For short trips, a shared bike can be an alternative to driving.
    # Our data show how often people rented bikes, not how many car trips they replaced.
    mo.vstack([
        mo.md(f"""
        ## Average daily rentals rose {daily_growth:.0%} in one year

        Capital Bikeshare averaged **{mean_daily.loc[2011]:,.0f} rentals a day in 2011** and **{mean_daily.loc[2012]:,.0f} in 2012**.

        To have bikes ready before class or work, operators need to know **when demand peaks**.

        ### What does the average hide?

        1. How does demand change by **year, month, weekday and hour**?
        2. How do **casual and registered riders** use the bikes differently?
        3. How much do daily rentals **vary**, and which days stand out?
        4. How do rentals vary with the **weather**?
        """),
        slide_number(2),
    ])


@app.cell(hide_code=True)
def _(day, hour, mo, slide_number):
    # Fanaee-T & Gama (2014) describe the source logs and weather matching.
    # Both files count the same trips. Summing the hourly counts by date reproduces day.csv.
    mo.vstack([
        mo.md(f"""
        ## Two views of the same {day["cnt"].sum():,} rentals

        Rent a bike to get to class and rent one again to get home. That’s **one rider, two rentals**.

        - **{len(day):,} days** let us compare typical days and spot unusually busy or quiet ones.
        - **{len(hour):,} recorded hours** show when people ride and how the weather changes within a day.

        Both files include casual and registered rentals, weather conditions and whether it was a working day.

        **Did a typical day get busier in 2012, or did a few very busy days pull up the average?**

        <small>Source · Fanaee-T (2013), [Bike Sharing](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository.</small>
        """),
        slide_number(3),
    ])


@app.cell
def _(mo, pd):
    # Read raw files next to this notebook. Derived columns are created on copies later.
    _folder = mo.notebook_dir()
    if _folder is None:
        raise RuntimeError("Open this notebook from its saved folder containing day.csv and hour.csv.")
    day = pd.read_csv(_folder / "day.csv", parse_dates=["dteday"])
    hour = pd.read_csv(_folder / "hour.csv", parse_dates=["dteday"])
    year = 2011 + day["yr"]
    return day, hour, year


@app.cell
def _(day, hour, year):
    # ── Shared aggregations ──────────────────────

    # Compare daily averages because 2012 had one extra day.
    mean_daily = day.groupby(year)["cnt"].mean()
    daily_growth = mean_daily.loc[2012] / mean_daily.loc[2011] - 1

    # Mean daily rentals per month; columns are yr (0 = 2011, 1 = 2012), index is mnth 1–12
    monthly_cnt_mean = day.groupby(["yr", "mnth"])["cnt"].mean().unstack("yr")

    # Mean hourly rentals per hour; columns are workingday (0 / 1), index is hr 0–23
    hourly_cnt_by_workingday = (
        hour.groupby(["workingday", "hr"])["cnt"]
        .mean()
        .unstack("workingday")
        .reindex(range(24))
    )

    # Mean hourly rentals per (weekday, hr) for the weekly heatmaps
    weekly_hourly_mean = hour.groupby(["weekday", "hr"])[["cnt", "casual", "registered"]].mean()

    # Rentals by user group
    yearly_user_sum = day.groupby("yr")[["casual", "registered"]].sum()
    weekday_user_mean = day.groupby("weekday")[["casual", "registered"]].mean()
    hourly_user_mean = hour.groupby("hr")[["casual", "registered"]].mean()

    # Daily working copy for the weather plots; day.csv and hour.csv stay unchanged.
    days = day.copy()
    days["year"] = year
    # hours with rain or snow (codes 3 and 4 in hour.csv) per day
    days["rain_hours"] = days["dteday"].map((hour["weathersit"] >= 3).groupby(hour["dteday"]).sum())
    return (
        daily_growth,
        days,
        hourly_cnt_by_workingday,
        hourly_user_mean,
        mean_daily,
        monthly_cnt_mean,
        weekday_user_mean,
        weekly_hourly_mean,
        yearly_user_sum,
    )


@app.cell
def _(days, pd):
    # Raw daily correlations within each year: no rows removed, no SciPy dependency.
    # Pearson correlation of average ranks is Spearman, including tied observations.
    _rows = []
    # rain_hours is the count of hourly weather codes 3 or 4 for each date, including zeros.
    for _variable in ["temp", "atemp", "hum", "windspeed", "rain_hours"]:
        for _year in [2011, 2012]:
            _pairs = days.loc[days["year"] == _year, [_variable, "cnt"]]
            _rows.append({"variable": _variable, "year": _year, "days": len(_pairs),
                          "Pearson r": _pairs[_variable].corr(_pairs["cnt"]),
                          "Spearman rho": _pairs[_variable].rank().corr(_pairs["cnt"].rank())})
    raw_weather_stats = pd.DataFrame(_rows).set_index(["variable", "year"])
    return (raw_weather_stats,)


@app.cell
def _(day, mo, plt):
    # ── Shared plot settings ─────────────────────

    # Slides are 16:9 and a plot image only shrinks to the slide width, never to its height.
    # Cap the displayed width (as a share of the slide width) from the figure's rendered aspect ratio,
    # so the plot height stays within `fill` of the slide height on any screen size: no scrolling.
    # Cells without output get no slide. Slides: 1 title, 2 introduction, 3 dataset,
    # 4–20 the plots in cell order, 21 conclusion.
    SLIDE_COUNT = 21

    def slide_number(slide):
        return mo.Html(f"<div style='text-align: right; font-size: 0.8rem; line-height: 1; color: #64748b'>{slide} / {SLIDE_COUNT}</div>")

    def fit_slide(fig, slide, fill=0.8):
        _bbox = fig.get_tightbbox()  # marimo renders figures with bbox_inches="tight"
        _width = min(100, fill * 9 / 16 * _bbox.width / _bbox.height * 100)
        plt.close(fig)
        return mo.vstack([
            mo.center(fig).style({"max-width": f"{_width:.1f}%", "margin": "0 auto"}),
            slide_number(slide),
        ])

    # User-group colours
    casual_color = "#1a80bb"
    registered_color = "#ea801c"

    # Year colours and chart style of the weather plots.
    # Applied only inside those cells via plt.rc_context, so the other plots keep their own style.
    YEAR_COLORS = {2011: "#1f77b4", 2012: "#d95f02"}
    WEATHER_STYLE = {
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True,
        "grid.color": "gray", "grid.linestyle": "--", "grid.linewidth": 0.5,
        "axes.titlesize": 30, "axes.titlepad": 20, "figure.titlesize": 30,
        "axes.labelsize": 20, "axes.labelpad": 20,
        "xtick.labelsize": 20, "ytick.labelsize": 20, "legend.fontsize": 20,
    }

    # Highlight the same two Fridays in every weather chart. The label offsets only move the text.
    def mark_fridays(ax, x, offsets=None, values=None, fmt=" · {:,.0f}"):
        fridays = [("2012-06-01", "s", "#842168"), ("2012-06-15", "^", "#00665B")]
        for n, (date, shape, colour) in enumerate(fridays):
            i = day.index[day["dteday"] == date][0]
            xy = (x.loc[i], day.loc[i, "cnt"])
            ax.scatter(*xy, marker=shape, s=360 if shape == "s" else 510,
                       color=colour, edgecolor="white", linewidth=2.6, zorder=8)
            if offsets is not None:
                dx, dy = offsets[n]
                value = day.loc[i, "cnt"] if values is None else values.loc[i]
                label = f"{day.loc[i, 'dteday'].day} Jun" + fmt.format(value, x=x.loc[i])
                ax.annotate(label, xy, xytext=(dx, dy), textcoords="offset points",
                            ha="left" if dx > 0 else "right", va="center",
                            color=colour, fontsize=17, weight="bold", zorder=7,
                            bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=colour, lw=1.3),
                            arrowprops=dict(arrowstyle="-", color=colour, lw=2, shrinkB=7))

    return (
        WEATHER_STYLE,
        YEAR_COLORS,
        casual_color,
        fit_slide,
        mark_fridays,
        registered_color,
        slide_number,
    )


@app.cell
def _(
    FancyBboxPatch,
    Line2D,
    Normalize,
    ScalarMappable,
    fit_slide,
    mo,
    np,
    plt,
    weekly_hourly_mean,
):
    def plot_weekly_heatmap(column, title, commute, leisure, svg_name, slide):
        """Weekly heatmap of mean hourly rentals of `column`, optionally outlining commute / leisure hours."""
        # ── Configuration ────────────────────────────
        weekday_order = [1, 2, 3, 4, 5, 6, 0]
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

        # ── Prepare data ─────────────────────────────
        heatmap = (
            weekly_hourly_mean[column]
            .unstack()
            .reindex(index=weekday_order, columns=range(24))
        )

        data = heatmap.to_numpy()

        # ── Figure ───────────────────────────────────
        fig, ax = plt.subplots(figsize=(12, 6), dpi=150)

        cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list(
            "slate_ocean",
            [
                "#f1f5f9",
                "#dce8f2",
                "#bfd5e6",
                "#8db5d1",
                "#6096ba",
                "#397aa5",
                "#24587e",
                "#16354f"
            ]
        )

        norm = Normalize(vmin=0, vmax=np.nanmax(data))

        fig.subplots_adjust(
            left=0.07, right=0.98,
            top=0.78, bottom=0.22
        )

        # ── Rounded cells ────────────────────────────
        for i in range(7):
            for j in range(24):
                value = data[i, j]
                missing = np.isnan(value)

                color = "#f1f5f9" if missing else cmap(norm(value))

                ax.add_patch(FancyBboxPatch(
                    (j + 0.05, i + 0.06),
                    0.90, 0.88,
                    boxstyle="round,pad=0,rounding_size=0.10",
                    facecolor=color,
                    linewidth=0
                ))

                luminance = (
                    1 if missing else
                    np.dot(color[:3], [0.2126, 0.7152, 0.0722])
                )

                ax.text(
                    j + 0.5, i + 0.5,
                    "—" if missing else f"{value:.0f}",
                    ha="center",
                    va="center",
                    fontsize=9,
                    color="white" if luminance < 0.48 else "#24343d"
                )

        # ── Highlighted periods ──────────────────────
        zones = []
        if commute:
            zones += [
                (7,  0, 3, 5, "#D1495B", "-"),
                (16, 0, 5, 5, "#D1495B", "-"),
            ]
        if leisure:
            zones += [
                (10, 5, 10, 2, "#E09F3E", "-")
            ]
        for x, y, w, h, color, ls in zones:
            ax.add_patch(FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0,rounding_size=0.12",
                facecolor="none",
                edgecolor=color,
                linewidth=2,
                linestyle=ls,
                zorder=5,
                clip_on=False
            ))

        # Weekday / weekend separator
        ax.axhline(5, color="#94a3b8", lw=0.8, alpha=0.5)

        # ── Axes ─────────────────────────────────────
        ax.set_xlim(0, 24)
        ax.set_ylim(7, 0)

        ax.set_xticks(np.arange(24) + 0.5)
        ax.set_xticklabels([f"{h:02d}" for h in range(24)])

        ax.set_yticks(np.arange(7) + 0.5)
        ax.set_yticklabels(days, fontsize=11)

        ax.xaxis.tick_top()
        ax.tick_params(length=0, pad=8)

        for spine in ax.spines.values():
            spine.set_visible(False)

        # ── Title ────────────────────────────────────
        fig.text(
            0.07, 0.94,
            title,
            fontsize=23, fontweight="bold"
        )

        fig.text(
            0.07, 0.88,
            "Average hourly rentals by day of week",
            fontsize=11, color="#64748b"
        )

        # ── Colorbar ─────────────────────────────────
        cax = fig.add_axes([0.72, 0.115, 0.25, 0.025])

        cb = fig.colorbar(
            ScalarMappable(norm=norm, cmap=cmap),
            cax=cax,
            orientation="horizontal"
        )

        cb.outline.set_visible(False)
        cb.ax.tick_params(length=0, labelsize=9)
        cb.set_label("Average rentals / hour", fontsize=9)

        # ── Legend ───────────────────────────────────
        legend = []
        if commute:
            legend.append(Line2D([0], [0], color="#D1495B", lw=2,
                                 label="Weekday commute hours"))
        if leisure:
            legend.append(Line2D([0], [0], color="#E09F3E", lw=2,
                                 label="Weekend leisure hours"))

        fig.legend(
            handles=legend,
            loc="lower left",
            bbox_to_anchor=(0.065, 0.065),
            frameon=False,
            fontsize=10
        )

        fig.savefig(
            mo.notebook_dir() / svg_name,
            bbox_inches="tight"
        )

        return fit_slide(fig, slide)

    return (plot_weekly_heatmap,)


@app.cell
def _(day, fit_slide, plt):

    _fig_yr, _ax_yr = plt.subplots(figsize=(12, 9))

    # ── Boxplot ────────────────────────────────

    _ax_yr.boxplot(
        [
            day[day["yr"] == _]["cnt"]
            for _ in range(2)
        ],
        tick_labels=["2011", "2012"],
        patch_artist=True,
        showmeans=True,
        widths=0.4,

        meanprops={
            "marker": "D",
            "markerfacecolor": "#334155",
            "markeredgecolor": "white",
            "markersize": 8
        },

        medianprops={
            "color": "#1e293b",
            "linewidth": 2.5
        },

        boxprops={
            "facecolor": "#cbd5e1",
            "edgecolor": "#64748b",
            "linewidth": 1.3
        },

        whiskerprops={
            "color": "#64748b",
            "linewidth": 1.3
        },

        capprops={
            "color": "#64748b",
            "linewidth": 1.3
        },

        flierprops={
            "marker": "o",
            "markerfacecolor": "#94a3b8",
            "markeredgecolor": "none",
            "markersize": 4,
            "alpha": 0.6
        }
    )

    # ── Clean axes ─────────────────────────────

    _ax_yr.spines[:].set_visible(False)

    _ax_yr.set_ylim(bottom=0)

    _ax_yr.set_ylabel(
        "Daily rental counts",
        fontsize=18,
        labelpad=20
    )

    _ax_yr.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    # Format thousands
    _ax_yr.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # Horizontal gridlines only
    _ax_yr.set_axisbelow(True)

    _ax_yr.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Statistical legend ──────────────────────

    _ax_yr.legend(
        handles=[
            plt.Line2D(
                [0], [0],
                color="#1e293b",
                linewidth=2.5,
                label="Median"
            ),

            plt.Line2D(
                [0], [0],
                marker="D",
                markerfacecolor="#334155",
                markeredgecolor="white",
                linestyle="none",
                markersize=8,
                label="Mean"
            ),

            plt.matplotlib.patches.Patch(
                facecolor="#cbd5e1",
                edgecolor="#64748b",
                label="Interquartile range"
            )
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=3,
        frameon=False,
        fontsize=13
    )

    # ── Title and subtitle ──────────────────────

    _fig_yr.text(
        0.12, 0.94,
        "Daily rental distribution by year",
        fontsize=26,
        fontweight="bold"
    )

    _fig_yr.text(
        0.12, 0.895,
        "Comparison of daily demand and variability in 2011 and 2012",
        fontsize=14,
        color="#64748b"
    )

    _fig_yr.subplots_adjust(
        left=0.12,
        right=0.97,
        top=0.79,
        bottom=0.10
    )

    fit_slide(_fig_yr, slide=4)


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
    return (year_selector,)


@app.cell(hide_code=True)
def _(Line2D, Patch, Rectangle, day, fit_slide, mo, plt, year_selector):
    _MONTHS = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]

    _year = year_selector.value
    _data = day if _year is None else day[day["yr"] == _year]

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

    # Caption inside the figure, so it scales with the plot on the slide
    _fig.text(
        0.5, -0.02,
        "Color encodes daily volume (cividis: navy = low, yellow = peak; grey = non-existent dates). "
        "White dots mark official holidays, and outlined tiles mark extreme anomalies.",
        ha="center", va="top", fontsize=12, color="#475569",
    )

    mo.vstack([
        year_selector,
        fit_slide(_fig, slide=5, fill=0.7),
    ])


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
    return (group_dropdown,)


@app.cell(hide_code=True)
def _(day, fit_slide, group_dropdown, mo, plt):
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
        for _, _group in day.groupby(_column)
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

    # Caption inside the figure, so it scales with the plot on the slide
    _fig.text(
        0.5, -0.02,
        "Box = IQR (middle 50%)  ·  Line = median  ·  Orange diamond = mean  ·  Dots = outliers (> 1.5 × IQR)",
        ha="center", va="top", fontsize=12, color="#475569",
    )

    mo.vstack([
        group_dropdown,
        fit_slide(_fig, slide=6, fill=0.7),
    ])


@app.cell
def _(mo):
    mo.md(r"""
    ###Temperature Correlation & Handoff to Minh
    > First is the **Pearson correlation coefficient**, which coes out to $r = 0.63$. In plain terms, it is the covariance between `temp_c` and `cnt` divided by the product of their standard deviations:

    $$r = \frac{\operatorname{cov}(\text{temp\_c}, \text{cnt})}{\operatorname{sd}(\text{temp\_c})\,\operatorname{sd}(\text{cnt})}$$

    > Second, because the scatter plot starts to flatten slightly above 30 °C—where extreme heat stops adding extra demand—we also computed the **Spearman rank correlation**, which comes out to $\rho = 0.62$. It applies the exact same formula to the **ranks** of `temp_c` and `cnt`:

    $$\rho = \frac{\operatorname{cov}(\operatorname{rank}(\text{temp\_c}), \operatorname{rank}(\text{cnt}))}{\operatorname{sd}(\operatorname{rank}(\text{temp\_c}))\,\operatorname{sd}(\operatorname{rank}(\text{cnt}))}$$

    > Seeing $r = 0.63$ and $\rho = 0.62$ sit nearly identically confirms that the temperature trend is strong and consistent. Notice, though, that wide vertical spread still remains at the same temperature—so I will now hand over to **Minh**, who will take this further and explain the other weather conditions.
    """)


@app.cell
def _(fit_slide, monthly_cnt_mean, plt):

    _fig_mnth, _ax_mnth = plt.subplots(figsize=(18, 9))

    _month_name = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]

    # ── Year 2011 ──────────────────────────────

    _ax_mnth.plot(
        range(1, 13),
        monthly_cnt_mean[0],
        color="#9299a3",
        linestyle="--",
        linewidth=3,
        marker="o",
        markersize=7,
        markeredgecolor="white",
        markeredgewidth=1.2,
        label="2011"
    )

    # ── Year 2012 ──────────────────────────────

    _ax_mnth.plot(
        range(1, 13),
        monthly_cnt_mean[1],
        color="#1e293b",
        linestyle="-",
        linewidth=3,
        marker="o",
        markersize=7,
        markeredgecolor="white",
        markeredgewidth=1.2,
        label="2012"
    )

    # ── Fill  ─────────────────────────────
    _ax_mnth.fill_between(
        range(1, 13),
        monthly_cnt_mean[0].reindex(range(1, 13)),
        monthly_cnt_mean[1].reindex(range(1, 13)),
        color="#94a3b8",
        alpha=0.15,
        linewidth=0,
        zorder=0
    )

    # ── Clean axes ─────────────────────────────

    _ax_mnth.spines[:].set_visible(False)

    _ax_mnth.set_xlim(0.7, 12.3)
    _ax_mnth.set_ylim(bottom=0)

    _ax_mnth.set_xticks(range(1, 13))
    _ax_mnth.set_xticklabels(_month_name)

    _ax_mnth.set_ylabel(
        "Average daily rentals",
        fontsize=18,
        labelpad=20
    )

    _ax_mnth.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    # Format thousands
    _ax_mnth.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # ── Horizontal gridlines ───────────────────

    _ax_mnth.set_axisbelow(True)

    _ax_mnth.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Title and subtitle ─────────────────────

    _fig_mnth.text(
        0.10, 0.94,
        "Monthly rental demand by year",
        fontsize=28,
        fontweight="bold"
    )

    _fig_mnth.text(
        0.10, 0.895,
        "Comparison of seasonal demand patterns in 2011 and 2012",
        fontsize=15,
        color="#64748b"
    )

    # ── Legend ─────────────────────────────────

    _ax_mnth.legend(
        loc="upper right",
        fontsize=16,
        frameon=False,
        ncol=2,
        handlelength=3
    )

    # ── Layout ─────────────────────────────────

    _fig_mnth.subplots_adjust(
        left=0.10,
        right=0.98,
        top=0.82,
        bottom=0.10
    )

    fit_slide(_fig_mnth, slide=7)


@app.cell
def _(WEATHER_STYLE, YEAR_COLORS, day, fit_slide, mark_fridays, plt, year):
    with plt.rc_context(WEATHER_STYLE):
        # 17 Aug 2012: all 24 hourly felt temperatures are 0 °C while the measured temperature is 21–32 °C,
        # most likely a recording error. Only this felt-temperature plot leaves that reading out (NaN).
        # .mask() returns a copy, so day.csv still contains it.
        _felt = (-16 + 66 * day["atemp"]).mask(day["dteday"] == "2012-08-17")
        _temps = {"temp": ("Measured temperature", -8 + 47 * day["temp"]),
                  "atemp": ("Felt temperature", _felt)}
        _fig, _axes = plt.subplots(1, 2, figsize=(18, 9), sharex=True, sharey=True)
        # Pearson and Spearman for temperature are presented in Q3, so this chart shows only the days.
        for _ax, (_variable, (_name, _values)) in zip(_axes, _temps.items()):
            for _y, _color in YEAR_COLORS.items():
                # a NaN value (the left-out reading) is not drawn
                _ax.scatter(_values[year == _y], day.loc[year == _y, "cnt"], s=30,
                            color=_color, alpha=0.6, linewidths=0, label=str(_y))
            # Label the two days once on the left. Keep their symbols on the felt-temperature plot.
            _offsets = [(25, -69), (-67, 19)] if _variable == "temp" else None
            mark_fridays(_ax, _values, _offsets, fmt=" · {x:.1f}°C\n{:,.0f} rentals")
            _ax.set_title(_name, fontsize=20)
            _ax.set_xlabel("°C")
        _axes[0].set_ylabel("Rentals per day")
        _axes[0].legend(loc="upper left", markerscale=2)
        _fig.suptitle("Warmer days tend to be busier, but the relationship bends")
        # Caption inside the figure, so it scales with the plot on the slide
        _fig.text(0.5, 0.01, "Measured and felt temperature show similar rental patterns.",
                  ha="center", va="bottom", fontsize=20)
        _fig.tight_layout(rect=(0, 0.05, 1, 1))
        _out = fit_slide(_fig, slide=8)
    _out


@app.cell
def _(
    WEATHER_STYLE,
    YEAR_COLORS,
    day,
    fit_slide,
    mark_fridays,
    plt,
    raw_weather_stats,
    year,
):
    with plt.rc_context(WEATHER_STYLE):
        _hum = 100 * day["hum"]
        _fig, _ax = plt.subplots(figsize=(12, 9))
        _q1, _q3 = _hum.quantile([0.25, 0.75])
        _ax.axvspan(_q1, _q3, color="#768493", alpha=0.10, zorder=0, label="Middle 50% of days")
        for _y, _color in YEAR_COLORS.items():
            _ax.scatter(_hum[year == _y], day.loc[year == _y, "cnt"], s=30,
                        color=_color, alpha=0.6, linewidths=0, label=str(_y))
        mark_fridays(_ax, _hum, [(47, 74), (-168, -73)], _hum, " · {:.0f}%")
        _stats = raw_weather_stats.loc["hum"]
        _ax.text(0.98, 0.97, "\n".join(f"{_y}: r {_stats.loc[_y, 'Pearson r']:.2f}; ρ {_stats.loc[_y, 'Spearman rho']:.2f}" for _y in YEAR_COLORS),
                 transform=_ax.transAxes, ha="right", va="top", fontsize=17,
                 bbox={"boxstyle": "round,pad=0.35", "fc": "white", "ec": "#cccccc", "alpha": 0.9})
        _flag = day["hum"] == 0
        _ax.annotate("10 Mar 2011\nzero humidity retained", xy=(0, day.loc[_flag, "cnt"].iloc[0]),
                     xytext=(6, 2600), fontsize=17, arrowprops={"arrowstyle": "->", "color": "#555555"},
                     bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#cccccc"})
        _ax.set(title="Daily humidity alone shows little consistent trend", xlabel="Relative humidity (%)", ylabel="Rentals per day")
        _ax.legend(loc="upper left", markerscale=2)
        # Caption inside the figure, so it scales with the plot on the slide
        _fig.text(0.5, 0.01, "Humidity alone does not separate busy from quiet days; humid days are often rainy days.",
                  ha="center", va="bottom", fontsize=17)
        _fig.tight_layout(rect=(0, 0.05, 1, 1))
        _out = fit_slide(_fig, slide=9)
    _out


@app.cell
def _(
    WEATHER_STYLE,
    YEAR_COLORS,
    day,
    fit_slide,
    mark_fridays,
    plt,
    raw_weather_stats,
    year,
):
    with plt.rc_context(WEATHER_STYLE):
        _wind = 67 * day["windspeed"]
        _fig, _ax = plt.subplots(figsize=(12, 9))
        _q1, _q3 = _wind.quantile([0.25, 0.75])
        _ax.axvspan(_q1, _q3, color="#768493", alpha=0.10, zorder=0, label="Middle 50% of days")
        for _y, _color in YEAR_COLORS.items():
            _ax.scatter(_wind[year == _y], day.loc[year == _y, "cnt"], s=30,
                        color=_color, alpha=0.6, linewidths=0, label=str(_y))
        mark_fridays(_ax, _wind, [(154, 57), (61, 53)], _wind, " · {:.1f}")
        _stats = raw_weather_stats.loc["windspeed"]
        _ax.text(0.98, 0.76, "\n".join(f"{_y}: r {_stats.loc[_y, 'Pearson r']:.2f}; ρ {_stats.loc[_y, 'Spearman rho']:.2f}" for _y in YEAR_COLORS),
                 transform=_ax.transAxes, ha="right", va="top", fontsize=17,
                 bbox={"boxstyle": "round,pad=0.35", "fc": "white", "ec": "#cccccc", "alpha": 0.9})
        _ax.set(title="Windier days tend to have fewer rentals", xlabel="Wind (67 × source value; unit undocumented)", ylabel="Rentals per day")
        # legend top right: the top left holds many calm, busy 2012 days
        _ax.legend(loc="upper right", markerscale=2)
        # Caption inside the figure, so it scales with the plot on the slide
        _fig.text(0.5, 0.01, "Weak negative association in both years: wind is at most a secondary signal.",
                  ha="center", va="bottom", fontsize=17)
        _fig.tight_layout(rect=(0, 0.05, 1, 1))
        _out = fit_slide(_fig, slide=10)
    _out


@app.cell
def _(WEATHER_STYLE, day, days, fit_slide, hour, mark_fridays, plt, year):
    with plt.rc_context(WEATHER_STYLE):
        # all four weather codes; code 4 (heavy rain/snow) never labels a whole day in day.csv
        _codes = {1: "Clear /\npartly cloudy", 2: "Mist /\ncloudy", 3: "Light\nrain / snow", 4: "Heavy\nrain / snow"}
        # box style of question 1, with a pale fill per year (2011 blue, 2012 orange)
        _fills = {2011: ("#dbeafe", "#4b78a8"), 2012: ("#fde0c5", "#d95f02")}
        _fig, _ax = plt.subplots(figsize=(12, 9))
        _ticks = []
        for _i, (_code, _label) in enumerate(_codes.items()):
            _n = []
            for _shift, (_y, (_face, _edge)) in zip((-0.19, 0.19), _fills.items()):
                _values = day.loc[(day["weathersit"] == _code) & (year == _y), "cnt"]
                _n.append(len(_values))
                if len(_values) == 0:   # nothing to draw for code 4
                    continue
                _ax.boxplot(_values, positions=[_i + _shift], widths=0.32, patch_artist=True, showmeans=True,
                            boxprops={"facecolor": _face, "edgecolor": _edge},
                            meanprops={"marker": "D", "markerfacecolor": "#d95f02", "markeredgecolor": "white",
                                       "markersize": 7},
                            medianprops={"color": "#1f2937", "linewidth": 2},
                            whiskerprops={"color": "#64748b"}, capprops={"color": "#64748b"},
                            flierprops={"marker": "o", "markerfacecolor": "#94a3b8", "markeredgecolor": "none",
                                        "markersize": 4, "alpha": 0.6})
            _ticks.append(f"{_label}\n(n={_n[0]}/{_n[1]})")
        # Both Fridays are in 2012, so use the centre of each orange box.
        _friday_x = day["weathersit"] - 1 + 0.19
        mark_fridays(_ax, _friday_x, [(52, 88), (35, 18)], days["rain_hours"], "\n{:.0f} wet hours")
        _ax.set_xticks(range(len(_codes)), _ticks)
        # keep the fourth category visible: it only occurs in single hours
        _ax.text(3, day["cnt"].max() / 2, f"No day has\nthis label:\nonly {(hour['weathersit'] == 4).sum()} single hours\nin hour.csv",
                 ha="center", va="center", fontsize=16, color="#6b7280")
        _ax.set_xlim(-0.6, len(_codes) - 0.4)
        _ax.grid(axis="x", visible=False)
        for _y, (_face, _edge) in _fills.items():
            _ax.scatter([], [], marker="s", s=200, facecolor=_face, edgecolor=_edge, label=str(_y))
        _ax.legend(loc="upper right")
        _ax.set(title="Rain/snow-labelled days are much quieter", ylabel="Rentals per day",
                xlabel="Weather category")
        _fig.tight_layout()
        _out = fit_slide(_fig, slide=11)
    _out


@app.cell
def _(
    WEATHER_STYLE,
    YEAR_COLORS,
    days,
    fit_slide,
    hour,
    mark_fridays,
    pd,
    plt,
    raw_weather_stats,
):
    with plt.rc_context(WEATHER_STYLE):
        # The tail is sparse: in 2012 just one day had exactly 17 wet hours.
        _labels = ["0 (dry)", "1–2", "3–5", "6–9", "10+"]
        _bands = pd.cut(days["rain_hours"], [-1, 0, 2, 5, 9, 24], labels=_labels)
        _groups = days.groupby([_bands, "year"], observed=True)["cnt"]
        _rain_means = _groups.mean().unstack("year")
        _rain_counts = _groups.size().unstack("year")
        _april_day = days.loc[days["dteday"] == "2012-04-22"].iloc[0]
        _april_x = _bands.cat.codes.loc[_april_day.name]

        # All three Sundays have 24 hourly records; 22 April is wet from its first wet hour to midnight.
        _date = _april_day["dteday"]
        _week = pd.Timedelta(days=7)
        _sundays = hour[hour["dteday"].isin([_date - _week, _date, _date + _week])]
        _wet = _sundays.loc[(_sundays["dteday"] == _date) & (_sundays["weathersit"] >= 3), "hr"]
        _start = _wet.min()
        assert len(_sundays) == 72 and _sundays.groupby("dteday")["hr"].nunique().min() == 24
        assert sorted(_wet) == list(range(_start, 24))
        # The same weekday one week before and one week after, shown next to 22 April.
        _near = days.set_index("dteday").loc[[_date - _week, _date + _week]]

        _fig, _ax = plt.subplots(figsize=(18, 8.5))
        _ink = "#172c42"
        _x = range(len(_labels))
        for _year, _color in YEAR_COLORS.items():
            # One pair per day, including dry days. Only the line uses the five group averages.
            _stats = raw_weather_stats.loc[("rain_hours", _year)]
            _r = _stats["Pearson r"]
            _rho = _stats["Spearman rho"]
            _key = f"{_year} average     r = {_r:.2f}     ρ = {_rho:.2f}".replace("-", "−")

            _values = _rain_means[_year]
            _offset = 25 if _year == 2012 else -23
            _ax.plot(_x, _values, color=_color, linewidth=4, marker="o", markersize=13,
                     markeredgecolor="white", markeredgewidth=1.5, label=_key)
            for _i, _value in enumerate(_values):
                # Keep the last blue label clear of the April diamond.
                _label_xy = (-63, -13) if _year == 2011 and _i == 4 else (0, _offset)
                _ax.annotate(f"{_value:,.0f}", (_i, _value), xytext=_label_xy,
                             textcoords="offset points", ha="center", va="center",
                             fontsize=19, weight="bold", color=_color)

        # Circles are group averages. The two Fridays and the April Sunday are individual days.
        mark_fridays(_ax, _bands.cat.codes, [(-42, 50), (36, 0)])
        # Q3's Sunday is one observation within the 2012 group at the right.
        _ax.scatter(_april_x, _april_day["cnt"], s=220, marker="D", facecolor=_ink,
                    edgecolor="white", linewidth=1.5, zorder=5)
        # Use the empty space below the lines: 22 April against the Sundays before and after.
        _ax.add_patch(plt.Rectangle((0.20, 330), 3.30, 1290, facecolor="#f2f6fa", edgecolor="#adc0cc"))
        _ax.annotate("", xy=(_april_x, _april_day["cnt"]), xytext=(3.50, _april_day["cnt"]),
                     arrowprops={"arrowstyle": "->", "color": _ink, "lw": 2, "shrinkB": 12})
        _ax.text(1.85, 1255, f"22 April 2012 (Q3)  ·  {_april_day['rain_hours']} wet hours  ·  {_april_day['cnt']:,} rentals",
                 ha="center", va="center", fontsize=22, weight="bold", color=_ink)
        _ax.text(1.85, 690, f"Sundays {(_date - _week).day} and {(_date + _week).day} April:  "
                 f"{_near['rain_hours'].iloc[0]} and {_near['rain_hours'].iloc[1]} wet hours  ·  "
                 f"{_near['cnt'].iloc[0]:,} and {_near['cnt'].iloc[1]:,} rentals",
                 ha="center", va="center", fontsize=20, color="#435c71")
        _ticks = [f"{_label}\n{_rain_counts.loc[_label, 2011]} / {_rain_counts.loc[_label, 2012]} days"
                  for _label in _labels]
        _ax.set_xticks(_x, _ticks)
        _ax.set_yticks(range(0, 8001, 1000), [f"{_v:,}" for _v in range(0, 8001, 1000)])
        _ax.set_xlim(-0.24, 4.24)
        _ax.set_ylim(0, 8400)
        _ax.set(title="Days with 10+ wet hours averaged about half as many rentals as dry days",
                xlabel="Recorded hours of rain or snow per day    (day counts shown as 2011 / 2012)", ylabel="Rentals per day")
        _ax.grid(axis="x", visible=False)
        _ax.legend(loc="upper right", title="Pearson r and Spearman ρ use individual days",
                   title_fontsize=17, fontsize=18, edgecolor="#c8d3df", framealpha=1)
        _fig.tight_layout()
        _out = fit_slide(_fig, slide=12)
    _out


@app.cell
def _(day, fit_slide, plt):

    _fig_weekday, _ax_weekday = plt.subplots(figsize=(12, 9))

    # ── Boxplot ────────────────────────────────

    _box_weekday = _ax_weekday.boxplot(
        [
            day[day["weekday"] == _day]["cnt"] for _day in [1, 2, 3, 4, 5, 6, 0]
        ],
        tick_labels=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        patch_artist=True,
        showmeans=True,
        widths=0.55,

        meanprops={
            "marker": "D",
            "markerfacecolor": "#334155",
            "markeredgecolor": "white",
            "markersize": 8
        },

        medianprops={
            "color": "#1e293b",
            "linewidth": 2.5
        },

        boxprops={
            "edgecolor": "#64748b",
            "linewidth": 1.3
        },

        whiskerprops={
            "color": "#64748b",
            "linewidth": 1.3
        },

        capprops={
            "color": "#64748b",
            "linewidth": 1.3
        },

        flierprops={
            "marker": "o",
            "markerfacecolor": "#94a3b8",
            "markeredgecolor": "none",
            "markersize": 4,
            "alpha": 0.6
        }
    )

    # ── Weekday / weekend distinction ──────────

    for _i, _box in enumerate(_box_weekday["boxes"]): #enumerate function loops over an iterable, getting both the index and the value
        _box.set_facecolor(
            "#cbd5e1" if _i < 5 else "#C8DFCB"
        )

    # ── Grouping strip below the axis ───────────

    for _start, _width, _label, _color in [
        (0.55, 4.9, "Monday – Friday", "#cbd5e1"),
        (5.55, 1.9, "Weekend", "#C8DFCB")
    ]:

        _ax_weekday.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (_start, -0.15), #bottom left position
                _width,
                0.06, # height
                boxstyle="round,pad=0,rounding_size=0.02", #rounded corners, no additional padding, corner curvature 0.02
                transform=_ax_weekday.get_xaxis_transform(),
                facecolor=_color,
                linewidth=0,
                clip_on=False
            )
        )

        _ax_weekday.text(
            _start + _width / 2,
            -0.15 + 0.06/2,
            _label,
            transform=_ax_weekday.get_xaxis_transform(),
            ha="center", # make sure text is centered horizontally
            va="center", # vertically
            fontsize=14,
            color="#334155"
        )

    # ── Clean axes ─────────────────────────────

    _ax_weekday.spines[:].set_visible(False)

    _ax_weekday.set_ylim(bottom=0)

    _ax_weekday.set_ylabel(
        "Daily rental counts",
        fontsize=18,
        labelpad=20
    )

    _ax_weekday.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    # Format thousands
    _ax_weekday.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # Horizontal gridlines only
    _ax_weekday.set_axisbelow(True)

    _ax_weekday.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Statistical legend ──────────────────────

    _ax_weekday.legend(
        handles=[
            plt.Line2D(
                [0], [0],
                color="#1e293b",
                linewidth=2.5,
                label="Median"
            ),

            plt.Line2D(
                [0], [0],
                marker="D",
                markerfacecolor="#334155",
                markeredgecolor="white",
                linestyle="none",
                markersize=8,
                label="Mean"
            ),

            plt.matplotlib.patches.Patch(
                facecolor="#cbd5e1",
                edgecolor="#64748b",
                label="Interquartile range"
            )
        ],
        # legend placement
        loc="upper center",
        bbox_to_anchor=(0.5, 1.09),
        ncol=3,
        frameon=False,
        fontsize=13
    )

    # ── Title and subtitle ──────────────────────

    _fig_weekday.text(
        0.12, 0.94,
        "Daily rental distribution by day of week",
        fontsize=26,
        fontweight="bold"
    )

    _fig_weekday.text(
        0.12, 0.895,
        "Comparison of daily demand and variability",
        fontsize=14,
        color="#64748b"
    )

    _fig_weekday.subplots_adjust(
        left=0.12,
        right=0.97,
        top=0.79,
        bottom=0.19
    )

    fit_slide(_fig_weekday, slide=13)


@app.cell
def _(
    casual_color,
    day,
    fit_slide,
    pd,
    plt,
    registered_color,
    yearly_user_sum,
):
    _yearly = pd.DataFrame(
        {
            "casual": yearly_user_sum["casual"].sort_index().values,
            "registered": yearly_user_sum["registered"].sort_index().values,
        },
        index=["2011", "2012"],
    )

    _total = day[["casual", "registered"]].sum().rename("Total").to_frame().T
    _counts = pd.concat([_total, _yearly])

    _pct = _counts.div(_counts.sum(axis=1), axis=0) * 100

    _fig, _ax = plt.subplots()
    _b1 = _ax.bar(_pct.index, _pct["casual"], label="casual", color=casual_color)
    _b2 = _ax.bar(_pct.index, _pct["registered"], bottom=_pct["casual"],
                  label="registered", color=registered_color)

    _ax.bar_label(_b1, fmt="%.1f%%", label_type="center", color="white")
    _ax.bar_label(_b2, fmt="%.1f%%", label_type="center", color="white")

    _ax.axvline(0.5, color="grey", linestyle="--", linewidth=1)

    _ax.set_ylabel("Percentage (%)")
    _ax.set_ylim(0, 100)
    _ax.set_title("Group percentage: total and per year")
    _ax.legend()
    plt.tight_layout()
    fit_slide(_fig, slide=14)


@app.cell
def _(casual_color, fit_slide, plt, registered_color, weekday_user_mean):
    _user_means = {
        "registered": weekday_user_mean["registered"],
        "casual": weekday_user_mean["casual"]
    }


    _fig, _ax = plt.subplots()

    _res = _ax.grouped_bar(_user_means, tick_labels = ["Sun","Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], group_spacing=1, colors=[registered_color, casual_color])

    _ax.set_ylabel('Mean')
    _ax.set_title('Mean weekday usage by user group')

    fit_slide(_fig, slide=15)


@app.cell
def _(plot_weekly_heatmap):
    plot_weekly_heatmap(
        "cnt",
        "Weekly Bike-Sharing Demand",
        commute=True,
        leisure=True,
        svg_name="weekly_demand_heatmap.svg",
        slide=16,
    )


@app.cell
def _(fit_slide, hourly_cnt_by_workingday, plt):
    _fig_hr, _ax_hr = plt.subplots(figsize=(18, 9))

    # ── Data preparation ─────────────────────────

    _hr_working = hourly_cnt_by_workingday[1]
    _hr_nonworking = hourly_cnt_by_workingday[0]

    # ── Main dashed curves ───────────────────────

    _ax_hr.plot(
        _hr_working.index,
        _hr_working.values,
        color="#1e293b",
        linewidth=2.6,
        linestyle="--",
        label="Working days",
        zorder=2
    )

    _ax_hr.plot(
        _hr_nonworking.index,
        _hr_nonworking.values,
        color="#9299a3",
        linewidth=2.6,
        linestyle="--",
        label="Non-working days",
        zorder=2
    )

    # ── Highlighted peak segments as solid lines ─

    for _start, _end in [(7, 9), (16, 20)]:
        _segment = _hr_working.loc[_start:_end]
        _ax_hr.plot(
            _segment.index,
            _segment.values,
            color="#1e293b",
            linewidth=3.6,
            linestyle="-",
            solid_capstyle="round",
            zorder=4
        )

    _segment = _hr_nonworking.loc[10:19]
    _ax_hr.plot(
        _segment.index,
        _segment.values,
        color="#9299a3",
        linewidth=3.6,
        linestyle="-",
        solid_capstyle="round",
        zorder=4
    )

    # ── Optional markers only on peak hours ──────
    for _series, _hours, _color in [
        (_hr_working, [7, 8, 9, 16, 17, 18, 19, 20], "#1e293b"),
        (_hr_nonworking, [10, 11, 12, 13, 14, 15, 16, 17, 18, 19], "#9299a3")
    ]:
        _ax_hr.scatter(
            _hours,
            _series.loc[_hours],
            color=_color,
            s=28,
            zorder=5
        )

    # ── Clean axes ───────────────────────────────

    _ax_hr.spines[:].set_visible(False)

    _ax_hr.set_xlim(-0.5, 23.5)
    _ax_hr.set_ylim(
        0,
        max(_hr_working.max(), _hr_nonworking.max()) * 1.15
    )

    _ax_hr.set_xticks(range(24))
    _ax_hr.set_xticklabels([f"{h:02d}" for h in range(24)])

    _ax_hr.set_ylabel(
        "Average hourly rentals",
        fontsize=18,
        labelpad=20
    )

    _ax_hr.tick_params(
        axis="both",
        labelsize=15,
        length=0,
        pad=10
    )

    _ax_hr.set_axisbelow(True)

    _ax_hr.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Background timeline tracks ───────────────

    for _y, _label in [
        (-0.16, "Working days"),
        (-0.26, "Non-working days")
    ]:
        _ax_hr.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (-0.5, _y),
                24, 0.065,
                boxstyle="round,pad=0,rounding_size=0.025",
                transform=_ax_hr.get_xaxis_transform(),
                facecolor="#f1f5f9",
                linewidth=0,
                clip_on=False
            )
        )

        _ax_hr.text(
            -0.8, _y + 0.0325,
            _label,
            transform=_ax_hr.get_xaxis_transform(),
            ha="right",
            va="center",
            fontsize=13,
            color="#475569"
        )

    # ── Highlighted timeline windows ─────────────

    for _start, _end, _y, _color, _label in [
        (7, 9, -0.16, "#334155", "07–09"),
        (16, 20, -0.16, "#334155", "16–20"),
        (10, 19, -0.26, "#7b8491", "10–19 · Leisure hours")
    ]:
        _ax_hr.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (_start - 0.5, _y),
                _end - _start + 1,
                0.065,
                boxstyle="round,pad=0,rounding_size=0.025",
                transform=_ax_hr.get_xaxis_transform(),
                facecolor=_color,
                linewidth=0,
                clip_on=False
            )
        )

        _ax_hr.text(
            (_start + _end) / 2,
            _y + 0.0325,
            _label,
            transform=_ax_hr.get_xaxis_transform(),
            ha="center",
            va="center",
            fontsize=12,
            color="white"
        )

    # ── Title and subtitle ───────────────────────

    _fig_hr.text(
        0.15, 0.94,
        "Hourly rental demand by day type",
        fontsize=28,
        fontweight="bold"
    )

    _fig_hr.text(
        0.15, 0.895,
        "Comparing commuting and leisure demand patterns",
        fontsize=15,
        color="#64748b"
    )

    # ── Legend ───────────────────────────────────

    _ax_hr.legend(
        loc="upper right",
        fontsize=15,
        frameon=False,
        ncol=2,
        handlelength=3
    )

    # ── Layout ───────────────────────────────────

    _fig_hr.subplots_adjust(
        left=0.15,
        right=0.98,
        top=0.82,
        bottom=0.26
    )

    fit_slide(_fig_hr, slide=17)


@app.cell
def _(plot_weekly_heatmap):
    plot_weekly_heatmap(
        "casual",
        "Weekly Bike-Sharing Demand of casual users",
        commute=False,
        leisure=True,
        svg_name="weekly_demand_heatmap_casual.svg",
        slide=18,
    )


@app.cell
def _(plot_weekly_heatmap):
    plot_weekly_heatmap(
        "registered",
        "Weekly Bike-Sharing Demand of registered Users",
        commute=True,
        leisure=False,
        svg_name="weekly_demand_heatmap_registered.svg",
        slide=19,
    )


@app.cell
def _(fit_slide, hourly_user_mean, plt):
    _fig_hr, _ax_hr = plt.subplots(figsize=(8,6))
    _ax_hr.spines[['right', 'top']].set_visible(False)

    plt.plot(range(0, 24), hourly_user_mean["registered"], linestyle = "--", marker = "o", label = 'registered')
    plt.plot(range(0, 24), hourly_user_mean["casual"], linestyle = "--", marker = "o", label = 'casual')
    plt.xlabel("Hours")
    plt.ylabel("Mean hourly rental counts")
    plt.title("Mean hourly rental counts", fontsize = 15)
    _ax_hr.set_axisbelow(True)
    _ax_hr.grid(color='gray', linestyle='--', linewidth=0.5)
    plt.legend()
    fit_slide(_fig_hr, slide=20)


@app.cell(hide_code=True)
def _(daily_growth, day, days, hour, mo, slide_number):
    # Every number on this slide is computed from the data shown in the plots
    _busy = day.groupby("mnth")["cnt"].mean()
    _busy = _busy[_busy >= 5000].index      # months averaging at least 5,000 rentals per day
    assert list(_busy) == list(range(_busy.min(), _busy.max() + 1)), "high-demand months are not contiguous"
    _month = lambda m: day.loc[day["mnth"] == m, "dteday"].iloc[0].strftime("%B")
    _work = hour[hour["workingday"] == 1].groupby("hr")["cnt"].mean()
    _casual_share = day.groupby("workingday")["casual"].sum() / day.groupby("workingday")["cnt"].sum()
    _registered_share = day["registered"].sum() / day["cnt"].sum()
    # mean rentals on days with 10+ wet hours relative to dry days (0 wet hours), per year
    _dry = days[days["rain_hours"] == 0].groupby("year")["cnt"].mean()
    _wet_ratio = days[days["rain_hours"] >= 10].groupby("year")["cnt"].mean() / _dry
    _low, _high = day.loc[day["cnt"].idxmin()], day.loc[day["cnt"].idxmax()]
    mo.vstack([
        mo.md(f"""
        ## Conclusion

        - **Average daily rentals rose {daily_growth:.0%}** from 2011 to 2012.
        - **Season:** busiest from {_month(_busy.min())} to {_month(_busy.max())}
        - **Time of day:** working days peak at {_work.loc[:12].idxmax():02d}:00 and {_work.loc[13:].idxmax():02d}:00, other days at midday
        - **Riders:** Ratio 4:1 registered: casual users; casual users mainly occupy the weekend usage, registered users mainly occupy the non-working days.
        - **Weather:** temperature matters most (r = {day["temp"].corr(day["cnt"]):.2f}); rain shows correlation but not as strong as temperature; humidity, windspeed barely shows any link to bike rentals.
        - **Most extreme days:** {_low["cnt"]:,} rentals (Hurricane Sandy, {_low["dteday"].day} {_low["dteday"]:%b %Y}) to {_high["cnt"]:,} ({_high["dteday"].day} {_high["dteday"]:%b %Y})
        """),
        slide_number(21),
    ])


if __name__ == "__main__":
    app.run()
