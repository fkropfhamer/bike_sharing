import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    #**How does bike-sharing activity vary across weekdays, months, years and throughout the day?**
    ---
    """)
    return


@app.cell
def _():
    # Import some libraries
    # ---------------------
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator
    from matplotlib.patches import FancyBboxPatch, Rectangle
    from matplotlib.colors import Normalize
    from matplotlib.cm import ScalarMappable
    from matplotlib.lines import Line2D
    import pandas as pd

    return FancyBboxPatch, Line2D, Normalize, ScalarMappable, np, pd, plt


@app.cell
def _(pd):
    # Read data
    # ---------

    data_day = pd.read_csv("day.csv")
    data_hr = pd.read_csv("hour.csv")

    weekday_data = data_day.groupby(data_day["weekday"])["cnt"].agg(mean="mean", median="median", n="count").reset_index()
    mnth_data = data_day.groupby("mnth")["cnt"].agg(mean="mean", median="median", n="count").reset_index()
    mnth_data_2011 = data_day[data_day["yr"]==0].groupby("mnth")["cnt"].agg(mean="mean", median="median", n="count").reset_index()
    mnth_data_2012 = data_day[data_day["yr"]==1].groupby("mnth")["cnt"].agg(mean="mean", median="median", n="count").reset_index()
    yr_data = data_day.groupby("yr")["cnt"].agg(mean="mean", median="median", n="count").reset_index()
    hr_data = data_hr.groupby("hr")["cnt"].agg(mean="mean", median="median", n="count").reset_index()

    print(data_hr[data_hr["registered"] == 0][data_hr["casual"]==0])
    return (
        data_day,
        data_hr,
        hr_data,
        mnth_data,
        mnth_data_2011,
        mnth_data_2012,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##*Comment*:
    Hour data points with zero rental count was not registered.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **Rental counts in years**
    """)
    return


@app.cell
def _(data_day, mo, plt):

    fig_yr, ax_yr = plt.subplots(figsize=(12, 9))

    # ── Boxplot ────────────────────────────────

    ax_yr.boxplot(
        [
            data_day[data_day["yr"] == _]["cnt"]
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

    ax_yr.spines[:].set_visible(False)

    ax_yr.set_ylim(bottom=0)

    ax_yr.set_ylabel(
        "Daily rental counts",
        fontsize=18,
        labelpad=20
    )

    ax_yr.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    # Format thousands
    ax_yr.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # Horizontal gridlines only
    ax_yr.set_axisbelow(True)

    ax_yr.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Statistical legend ──────────────────────

    ax_yr.legend(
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

    fig_yr.text(
        0.12, 0.94,
        "Daily rental distribution by year",
        fontsize=26,
        fontweight="bold"
    )

    fig_yr.text(
        0.12, 0.895,
        "Comparison of daily demand and variability in 2011 and 2012",
        fontsize=14,
        color="#64748b"
    )

    fig_yr.subplots_adjust(
        left=0.12,
        right=0.97,
        top=0.79,
        bottom=0.10
    )

    mo.center(fig_yr)

    # order 1
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##*Comment*:
    The mean daily rent amounts in 2012 clearly exceed that of year 2011. This indicates that Bike-Sharing was gaining more popularity. The system was first established in September 2010. 2011 was the first operational year. The number of stations in 2012 nearly doubled that of 2011. (SOURCE)
    """)
    return


@app.cell(hide_code=True)
def _():
    """
    # Plotting 2011 2012 weekday
    weekday_data_2011 = data_day[data_day["yr"]==0].groupby("weekday")["cnt"].agg(mean="mean", median="median", n="count").reset_index()
    weekday_data_2012 = data_day[data_day["yr"]==1].groupby("weekday")["cnt"].agg(mean="mean", median="median", n="count").reset_index()

    fig_weekday_2011, ax_weekday_2011 = plt.subplots(figsize=(12,9))
    ax_weekday.spines[['right', 'top']].set_visible(False)
    plt.boxplot([data_day[data_day["yr"] == 0][data_day["weekday"] == _]["cnt"] for _ in range(7)],
                tick_labels = ["Sun","Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], #0-6 corresponds to Sunday to Saturday
                patch_artist = True,
                showmeans = True,
                meanprops = {
                    "marker": "D",
                    "markerfacecolor": "#d95f02",
                    "markeredgecolor": "white",
                    "markersize": 7,
                },
                medianprops = {"color": "#1f2937", "linewidth": 2},
                boxprops = {"facecolor": "#dbeafe", "edgecolor": "#4b78a8"},
                whiskerprops = {"color": "#64748b"},
                capprops = {"color": "#64748b"},
                flierprops={
                    "marker": "o",
                    "markerfacecolor": "#94a3b8",
                    "markeredgecolor": "none",
                    "markersize": 4,
                    "alpha": 0.6,
                }
               )

    plt.xlabel("Weekdays", fontsize = 20, labelpad = 20)
    plt.ylabel("Daily rental counts", fontsize = 20, labelpad = 20)
    plt.title("Daily rental counts in weekdays in 2011", fontsize=30, pad = 20)
    ax_weekday_2011.tick_params(axis="both", labelsize=20)
    ax_weekday_2011.set_axisbelow(True) # Ensures grid lines are drawn below other elements
    ax_weekday_2011.grid(color='gray', linestyle='--', linewidth=0.5)

    mo.center(fig_weekday_2011)
    """
    return


@app.cell(hide_code=True)
def _():
    """
    fig_weekday_2012, ax_weekday_2012 = plt.subplots(figsize=(12,9))
    ax_weekday.spines[['right', 'top']].set_visible(False)
    plt.boxplot([data_day[data_day["yr"] == 1][data_day["weekday"] == _]["cnt"] for _ in range(7)],
                tick_labels = ["Sun","Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], #0-6 corresponds to Sunday to Saturday
                patch_artist = True,
                showmeans = True,
                meanprops = {
                    "marker": "D",
                    "markerfacecolor": "#d95f02",
                    "markeredgecolor": "white",
                    "markersize": 7,
                },
                medianprops = {"color": "#1f2937", "linewidth": 2},
                boxprops = {"facecolor": "#dbeafe", "edgecolor": "#4b78a8"},
                whiskerprops = {"color": "#64748b"},
                capprops = {"color": "#64748b"},
                flierprops={
                    "marker": "o",
                    "markerfacecolor": "#94a3b8",
                    "markeredgecolor": "none",
                    "markersize": 4,
                    "alpha": 0.6,
                }
               )

    plt.xlabel("Weekdays", fontsize = 20, labelpad = 20)
    plt.ylabel("Daily rental counts", fontsize = 20, labelpad = 20)
    plt.title("Daily rental counts in weekdays in 2012", fontsize=30, pad = 20)
    ax_weekday_2012.tick_params(axis="both", labelsize=20)
    ax_weekday_2012.set_axisbelow(True) # Ensures grid lines are drawn below other elements
    ax_weekday_2012.grid(color='gray', linestyle='--', linewidth=0.5)

    mo.center(fig_weekday_2012)
    """
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **Rental counts in months**
    """)
    return


@app.cell
def _(mnth_data_2011, mnth_data_2012, mo, plt):

    fig_mnth, ax_mnth = plt.subplots(figsize=(18, 9))

    month_name = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]

    # ── Year 2011 ──────────────────────────────

    ax_mnth.plot(
        range(1, 13),
        mnth_data_2011["mean"],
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

    ax_mnth.plot(
        range(1, 13),
        mnth_data_2012["mean"],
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
    ax_mnth.fill_between(
        range(1, 13),
        mnth_data_2011.set_index("mnth")["mean"].reindex(range(1, 13)),
        mnth_data_2012.set_index("mnth")["mean"].reindex(range(1, 13)),
        color="#94a3b8",
        alpha=0.15,
        linewidth=0,
        zorder=0
    )

    # ── Clean axes ─────────────────────────────

    ax_mnth.spines[:].set_visible(False)

    ax_mnth.set_xlim(0.7, 12.3)
    ax_mnth.set_ylim(bottom=0)

    ax_mnth.set_xticks(range(1, 13))
    ax_mnth.set_xticklabels(month_name)

    ax_mnth.set_ylabel(
        "Average daily rentals",
        fontsize=18,
        labelpad=20
    )

    ax_mnth.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    # Format thousands
    ax_mnth.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # ── Horizontal gridlines ───────────────────

    ax_mnth.set_axisbelow(True)

    ax_mnth.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Title and subtitle ─────────────────────

    fig_mnth.text(
        0.10, 0.94,
        "Monthly rental demand by year",
        fontsize=28,
        fontweight="bold"
    )

    fig_mnth.text(
        0.10, 0.895,
        "Comparison of seasonal demand patterns in 2011 and 2012",
        fontsize=15,
        color="#64748b"
    )

    # ── Legend ─────────────────────────────────

    ax_mnth.legend(
        loc="upper right",
        fontsize=16,
        frameon=False,
        ncol=2,
        handlelength=3
    )

    # ── Layout ─────────────────────────────────

    fig_mnth.subplots_adjust(
        left=0.10,
        right=0.98,
        top=0.82,
        bottom=0.10
    )

    mo.center(fig_mnth)

    # order 4
    return (month_name,)


@app.cell
def _():
    """
    fig_mnth_2012, ax_mnth_2012 = plt.subplots(figsize=(8,6))
    ax_mnth_2012.spines[['right', 'top']].set_visible(False)
    plt.bar(mnth_data_2012["mnth"], mnth_data_2012["mean"])
    plt.xlabel("Months")
    plt.ylabel("Mean daily rental counts")
    plt.title("Mean daily rental counts in months in 2012", fontsize = 15)
    ax_mnth_2012.set_axisbelow(True) # Ensures grid lines are drawn below other elements
    ax_mnth_2012.grid(color='gray', linestyle='--', linewidth=0.5)
    plt.show()
    """
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### ***Highlight months with high mean daily rental counts (over 5000)***
    """)
    return


@app.cell
def _(mnth_data, mo, month_name, plt):

    highlight_colour_mnth = "#334155"
    non_highlight_colour_mnth = "#b9c3cf"
    cut_off_mnth = 5000

    mnth_data_copy = mnth_data.copy().sort_values("mnth")

    mnth_data_copy["colours"] = mnth_data_copy["mean"].apply(
        lambda x: highlight_colour_mnth
        if x >= cut_off_mnth
        else non_highlight_colour_mnth
    )

    fig_mnth_2, ax_mnth_2 = plt.subplots(figsize=(18, 9))

    # ── Rounded bars ────────────────────────────

    for _month, _value, _colour in zip(
        mnth_data_copy["mnth"],
        mnth_data_copy["mean"],
        mnth_data_copy["colours"]
    ):
        ax_mnth_2.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (_month - 0.35, 0),
                0.70,
                _value,
                boxstyle="round,pad=0,rounding_size=0.08",
                mutation_aspect=250,
                facecolor=_colour,
                linewidth=0,
                zorder=3
            )
        )

        # Numerical annotations
        ax_mnth_2.annotate(
            f"{_value:,.0f}",
            (_month, _value),
            xytext=(0, 8),
            textcoords="offset points",
            ha="center",
            fontsize=14,
            fontweight="bold" if _value >= cut_off_mnth else "normal",
            color="#334155"
        )

    # ── Reference threshold ────────────────────

    ax_mnth_2.axhline(
        cut_off_mnth,
        color="#64748b",
        linestyle="--",
        linewidth=1.5,
        zorder=4
    )

    # ── High-demand month strip ─────────────────

    for _month, _value in zip(
        mnth_data_copy["mnth"],
        mnth_data_copy["mean"]
    ):
        if _value >= cut_off_mnth:
            ax_mnth_2.add_patch(
                plt.matplotlib.patches.Rectangle(
                    (_month - 0.5, -0.15),
                    1,
                    0.055,
                    transform=ax_mnth_2.get_xaxis_transform(),
                    facecolor=highlight_colour_mnth,
                    linewidth=0,
                    clip_on=False
                )
            )

    ax_mnth_2.text(
        6.5, -0.19,
        f"High-demand months · ≥ {cut_off_mnth:,} daily rentals",
        transform=ax_mnth_2.get_xaxis_transform(),
        ha="center",
        va="center",
        fontsize=14,
        color="#475569"
    )

    # ── Clean axes ──────────────────────────────

    ax_mnth_2.spines[:].set_visible(False)

    ax_mnth_2.set_xlim(0.5, 12.5)
    ax_mnth_2.set_ylim(
        0, mnth_data_copy["mean"].max() * 1.18
    )

    ax_mnth_2.set_xticks(range(1, 13))
    ax_mnth_2.set_xticklabels(month_name)

    ax_mnth_2.set_ylabel(
        "Average daily rentals",
        fontsize=18,
        labelpad=20
    )

    ax_mnth_2.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    ax_mnth_2.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # ── Horizontal gridlines ────────────────────

    ax_mnth_2.set_axisbelow(True)

    ax_mnth_2.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Title and subtitle ───────────────────────

    fig_mnth_2.text(
        0.10, 0.94,
        "Monthly rental demand",
        fontsize=28,
        fontweight="bold"
    )

    fig_mnth_2.text(
        0.10, 0.895,
        "Average daily rentals by calendar month · 2011–2012",
        fontsize=15,
        color="#64748b"
    )

    # ── Legend ──────────────────────────────────

    ax_mnth_2.legend(
        handles=[
            plt.matplotlib.patches.Patch(
                facecolor=highlight_colour_mnth,
                label=f"At least {cut_off_mnth:,}"
            ),
            plt.matplotlib.patches.Patch(
                facecolor=non_highlight_colour_mnth,
                label=f"Below {cut_off_mnth:,}"
            ),
            plt.Line2D(
                [0], [0],
                color="#64748b",
                linestyle="--",
                label="Threshold"
            )
        ],
        loc="upper right",
        frameon=False,
        fontsize=14,
        ncol=3
    )

    # ── Layout ──────────────────────────────────

    fig_mnth_2.subplots_adjust(
        left=0.10,
        right=0.98,
        top=0.82,
        bottom=0.22
    )

    mo.center(fig_mnth_2)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **Rental counts in weekdays**
    """)
    return


@app.cell
def _(data_day, mo, plt):

    fig_weekday, ax_weekday = plt.subplots(figsize=(12, 9))

    # ── Boxplot ────────────────────────────────

    _box_weekday = ax_weekday.boxplot(
        [
            data_day[data_day["weekday"] == _day]["cnt"] for _day in [1, 2, 3, 4, 5, 6, 0]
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

        ax_weekday.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (_start, -0.15), #bottom left position
                _width,
                0.06, # height
                boxstyle="round,pad=0,rounding_size=0.02", #rounded corners, no additional padding, corner curvature 0.02
                transform=ax_weekday.get_xaxis_transform(),
                facecolor=_color,
                linewidth=0,
                clip_on=False
            )
        )

        ax_weekday.text(
            _start + _width / 2,
            -0.15 + 0.06/2,
            _label,
            transform=ax_weekday.get_xaxis_transform(),
            ha="center", # make sure text is centered horizontally
            va="center", # vertically
            fontsize=14,
            color="#334155"
        )

    # ── Clean axes ─────────────────────────────

    ax_weekday.spines[:].set_visible(False)

    ax_weekday.set_ylim(bottom=0)

    ax_weekday.set_ylabel(
        "Daily rental counts",
        fontsize=18,
        labelpad=20
    )

    ax_weekday.tick_params(
        axis="both",
        labelsize=16,
        length=0,
        pad=10
    )

    # Format thousands
    ax_weekday.yaxis.set_major_formatter(
        plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}")
    )

    # Horizontal gridlines only
    ax_weekday.set_axisbelow(True)

    ax_weekday.grid(
        axis="y",
        color="#94a3b8",
        linewidth=0.7,
        alpha=0.25
    )

    # ── Statistical legend ──────────────────────

    ax_weekday.legend(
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

    fig_weekday.text(
        0.12, 0.94,
        "Daily rental distribution by day of week",
        fontsize=26,
        fontweight="bold"
    )

    fig_weekday.text(
        0.12, 0.895,
        "Comparison of daily demand and variability",
        fontsize=14,
        color="#64748b"
    )

    fig_weekday.subplots_adjust(
        left=0.12,
        right=0.97,
        top=0.79,
        bottom=0.19
    )

    mo.center(fig_weekday)

    # order 10
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##*Comment*:
    The mean daily rent amounts in two years 2011 and 2012 do not showcase big variation among the weekdays. The hidden patterns might pop up when we separate into registered and casual groups.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## **Rental counts throughout the day**
    """)
    return


@app.cell
def _(data_hr, mo, plt):
    fig_hr, ax_hr = plt.subplots(figsize=(18, 9))

    # ── Data preparation ─────────────────────────

    _hr_working = (
        data_hr[data_hr["workingday"] == 1]
        .groupby("hr")["cnt"]
        .mean()
        .reindex(range(24))
    )

    _hr_nonworking = (
        data_hr[data_hr["workingday"] == 0]
        .groupby("hr")["cnt"]
        .mean()
        .reindex(range(24))
    )

    # ── Main dashed curves ───────────────────────

    ax_hr.plot(
        _hr_working.index,
        _hr_working.values,
        color="#1e293b",
        linewidth=2.6,
        linestyle="--",
        label="Working days",
        zorder=2
    )

    ax_hr.plot(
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
        ax_hr.plot(
            _segment.index,
            _segment.values,
            color="#1e293b",
            linewidth=3.6,
            linestyle="-",
            solid_capstyle="round",
            zorder=4
        )

    _segment = _hr_nonworking.loc[10:19]
    ax_hr.plot(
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
        ax_hr.scatter(
            _hours,
            _series.loc[_hours],
            color=_color,
            s=28,
            zorder=5
        )

    # ── Clean axes ───────────────────────────────

    ax_hr.spines[:].set_visible(False)

    ax_hr.set_xlim(-0.5, 23.5)
    ax_hr.set_ylim(
        0,
        max(_hr_working.max(), _hr_nonworking.max()) * 1.15
    )

    ax_hr.set_xticks(range(24))
    ax_hr.set_xticklabels([f"{h:02d}" for h in range(24)])

    ax_hr.set_ylabel(
        "Average hourly rentals",
        fontsize=18,
        labelpad=20
    )

    ax_hr.tick_params(
        axis="both",
        labelsize=15,
        length=0,
        pad=10
    )

    ax_hr.set_axisbelow(True)

    ax_hr.grid(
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
        ax_hr.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (-0.5, _y),
                24, 0.065,
                boxstyle="round,pad=0,rounding_size=0.025",
                transform=ax_hr.get_xaxis_transform(),
                facecolor="#f1f5f9",
                linewidth=0,
                clip_on=False
            )
        )

        ax_hr.text(
            -0.8, _y + 0.0325,
            _label,
            transform=ax_hr.get_xaxis_transform(),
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
        ax_hr.add_patch(
            plt.matplotlib.patches.FancyBboxPatch(
                (_start - 0.5, _y),
                _end - _start + 1,
                0.065,
                boxstyle="round,pad=0,rounding_size=0.025",
                transform=ax_hr.get_xaxis_transform(),
                facecolor=_color,
                linewidth=0,
                clip_on=False
            )
        )

        ax_hr.text(
            (_start + _end) / 2,
            _y + 0.0325,
            _label,
            transform=ax_hr.get_xaxis_transform(),
            ha="center",
            va="center",
            fontsize=12,
            color="white"
        )

    # ── Title and subtitle ───────────────────────

    fig_hr.text(
        0.15, 0.94,
        "Hourly rental demand by day type",
        fontsize=28,
        fontweight="bold"
    )

    fig_hr.text(
        0.15, 0.895,
        "Comparing commuting and leisure demand patterns",
        fontsize=15,
        color="#64748b"
    )

    # ── Legend ───────────────────────────────────

    ax_hr.legend(
        loc="upper right",
        fontsize=15,
        frameon=False,
        ncol=2,
        handlelength=3
    )

    # ── Layout ───────────────────────────────────

    fig_hr.subplots_adjust(
        left=0.15,
        right=0.98,
        top=0.82,
        bottom=0.26
    )

    mo.center(fig_hr)

    # order 14
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### ***Rotate the bar plot, sort by rental counts, highlight the daily hours with highest rental counts (over 300), hide redundant axes, and label the bars***
    """)
    return


@app.cell
def _(hr_data, mo, plt):
    # Sort the hourly data frame by total counts
    hr_data_sorted = hr_data.sort_values(by = "mean")

    highlight_colour_hr = '#334155'
    non_highlight_colour_hr = '#b9c3cf'
    cut_off_hr = 3e2
    hr_data_sorted["colours"] = hr_data_sorted["mean"].apply(lambda x: highlight_colour_hr if x >= cut_off_hr else non_highlight_colour_hr)

    fig_hr_2, ax_hr_2 = plt.subplots(figsize=(18,12))
    bars_hr = plt.barh([f"{_}" for _ in hr_data_sorted["hr"]],
                       hr_data_sorted["mean"], # Set hours as strings so that the axis does not automatically sort the values
                       color = hr_data_sorted["colours"])

    plt.ylabel("Hours", fontsize = 15, labelpad = 15)
    plt.xlabel("Mean hourly rental counts", fontsize = 15, labelpad = 15)

    ax_hr_2.bar_label(bars_hr, fontsize = 15) # Set bar labels
    ax_hr_2.spines[['right', 'top', 'bottom', "left"]].set_visible(False) # Remove all edges
    ax_hr_2.xaxis.set_visible(False) # Remove x-axis

    ax_hr_2.axvline(x=cut_off_hr, zorder=0, color='grey', ls='--', lw=1.5)
    ax_hr_2.text(x=cut_off_hr, y=1, s='300 rented bikes', ha='center', 
            fontsize=22, bbox=dict(facecolor='white', edgecolor='grey', ls='--'))

    ax_hr_2.set_axisbelow(True) # Ensures grid lines are drawn below other elements
    ax_hr_2.grid(color='gray', linestyle='--', linewidth=0.2)

    ax_hr_2.tick_params(axis="both", labelsize=15)

    plt.title("Mean hourly rental counts", fontsize = 22, pad = 15)
    mo.center(fig_hr_2)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ##*Comment*:
    The mean hourly rent amounts in the two years 2011 and 2012 for hourly periods between 8 AM and 9 AM and between 4 PM and 8 PM exceed 300. A possible explanation is that these are common commute hours, which entail bigger numbers of rented bikes.
    """)
    return


@app.cell
def _(FancyBboxPatch, Line2D, Normalize, ScalarMappable, data_hr, mo, np, plt):


    # ── Configuration ────────────────────────────
    weekday_order = [1, 2, 3, 4, 5, 6, 0]
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    # ── Prepare data ─────────────────────────────
    heatmap = (
        data_hr.groupby(["weekday", "hr"])["cnt"]
        .mean()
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

    #cmap = plt.colormaps["Blues"]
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
    zones = [
        (7,  0, 3, 5, "#D1495B", "-"),
        (16, 0, 5, 5, "#D1495B", "-"),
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
        "Weekly Bike-Sharing Demand",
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
    legend = [
        Line2D([0], [0], color="#D1495B", lw=2,
               label="Weekday commute hours"),
        Line2D([0], [0], color="#E09F3E", lw=2,
               label="Weekend leisure hours")
    ]

    fig.legend(
        handles=legend,
        loc="lower left",
        bbox_to_anchor=(0.065, 0.065),
        frameon=False,
        fontsize=10
    )

    plt.savefig(
        "weekly_demand_heatmap.svg",
        bbox_inches="tight"
    )

    mo.center(fig)

    # order 13
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
