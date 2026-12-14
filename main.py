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
def _(mo, text_slide):
    text_slide("What drives bike-sharing demand?", mo.md(r"""
        <span style="font-size:23px;color:#64748b">Capital Bikeshare, Washington D.C. · 2011–2012</span>

        Presenters: *[add names]*
    """), 1, cover=True)


@app.cell(hide_code=True)
def _(mo, text_slide):
    text_slide("Four questions", mo.md(f"""
        1. **When** do people ride? Years, months, weekdays and hours
        2. **Who** rides? Casual and registered users
        3. How much does daily demand **vary**, and which days stand out?
        4. How is demand linked to the **weather**?
    """), 2)


@app.cell(hide_code=True)
def _(day, hour, mo, text_slide):
    # Dataset description: highlighted passages of Fanaee-T & Gama (2014), the source of day.csv / hour.csv
    text_slide("The dataset", mo.md(f"""
        - **Source:** 2-year usage log of Capital Bikeshare, Washington D.C., 2011–2012: 3,807,587 records
        - **Aggregated** into {len(hour):,} hours (hour.csv) and {len(day)} days (day.csv), {day["cnt"].sum():,} rentals in total
        - **Weather** (hourly history, Freemeteo): temperature, felt temperature, humidity, wind speed; each hour graded good, cloudy, bad or very bad (`weathersit` 1–4)
        - **Calendar:** official D.C. holidays mapped to the dates, giving holiday and working-day flags
        - **Daily scale:** daily averages of the weather variables, daily total of rented bikes as the target

        <small>Missing hourly weather reports were filled with the closest report. Source: Fanaee-T & Gama (2014), *Event labeling combining ensemble detectors and background knowledge*, Progress in Artificial Intelligence 2, 113–127; data via the UCI Machine Learning Repository.</small>
    """), 3)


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
    days["temp_c"] = -8 + 47 * days["temp"]
    # hours with rain or snow (codes 3 and 4 in hour.csv) per day
    days["rain_hours"] = days["dteday"].map((hour["weathersit"] >= 3).groupby(hour["dteday"]).sum())
    return (
        days,
        hourly_cnt_by_workingday,
        hourly_user_mean,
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
    # The year lines, boxplots, heatmap gradient and two accents come from question_1.py.
    YEAR_COLORS = {2011: "#9299a3", 2012: "#1e293b"}
    registered_color = "#1e293b"
    casual_color = "#8db5d1"
    slate_ocean = plt.matplotlib.colors.LinearSegmentedColormap.from_list(
        "slate_ocean",
        ["#f1f5f9", "#dce8f2", "#bfd5e6", "#8db5d1",
         "#6096ba", "#397aa5", "#24587e", "#16354f"],
    )

    # Keep the existing layout file. Cells 11 and 13 carry the two Q3 speaker notes.
    SLIDE_COUNT = 22

    def slide_number(slide):
        return mo.Html(
            f'<div style="text-align:right;font:14px DejaVu Sans,Arial,sans-serif;'
            f'color:#64748b">{slide} / {SLIDE_COUNT}</div>'
        )

    def text_slide(title, content, slide, cover=False):
        # Match the bold sans-serif titles and muted subtitles used in the Q1 charts.
        font = "DejaVu Sans, Arial, sans-serif"
        heading = mo.Html(
            f'<div role="heading" aria-level="1" style="font-family:{font};font-weight:700;'
            f'font-size:{40 if cover else 32}px;line-height:1.2;color:#1e293b">{title}</div>'
        )
        body = content.style({
            "font-family": font, "--text-font": font, "color": "#334155", "line-height": "1.5",
        })
        return mo.vstack([heading, body, slide_number(slide)], gap=1.1)

    def fit_slide(fig, slide, fill=0.82):
        # Account for the chart's actual aspect ratio and leave room for the controls.
        bounds = fig.get_tightbbox()
        width = min(100, fill * 9 / 16 * bounds.width / bounds.height * 100)
        plt.close(fig)
        return mo.vstack([
            mo.center(fig).style({"max-width": f"{width:.1f}%", "margin": "0 auto"}),
            slide_number(slide),
        ])

    def chart_title(fig, title, subtitle, left=0.10, size=26):
        fig.text(left, 0.94, title, fontsize=size, fontweight="bold")
        fig.text(left, 0.88, subtitle, fontsize=15, color="#64748b")

    def clean_axes(ax, ticks=16):
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="both", labelsize=ticks, length=0, pad=10)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#94a3b8", linewidth=0.7, alpha=0.25)
        ax.yaxis.set_major_formatter(plt.matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
        for axis in (ax.xaxis, ax.yaxis):
            axis.label.set_fontsize(18)
            axis.labelpad = 16

    def box_style(face="#cbd5e1", edge="#64748b", mean="#334155"):
        return dict(
            patch_artist=True, showmeans=True,
            boxprops=dict(facecolor=face, edgecolor=edge, linewidth=1.3),
            medianprops=dict(color="#1e293b", linewidth=2.5),
            meanprops=dict(marker="D", markerfacecolor=mean, markeredgecolor="white", markersize=8),
            whiskerprops=dict(color="#64748b", linewidth=1.3),
            capprops=dict(color="#64748b", linewidth=1.3),
            flierprops=dict(marker="o", markerfacecolor="#94a3b8", markeredgecolor="none", markersize=4),
        )

    # Use the same symbols for the two Fridays across all five Q4 charts.
    def mark_fridays(ax, x, offsets=None, values=None, fmt=" · {:,.0f}"):
        fridays = [("2012-06-01", "s", "#D1495B"), ("2012-06-15", "^", "#E09F3E")]
        for n, (date, shape, colour) in enumerate(fridays):
            i = day.index[day["dteday"] == date][0]
            xy = (x.loc[i], day.loc[i, "cnt"])
            ax.scatter(*xy, marker=shape, s=300 if shape == "s" else 400,
                       color=colour, edgecolor="white", linewidth=2.3, zorder=8)
            if offsets is not None:
                dx, dy = offsets[n]
                value = day.loc[i, "cnt"] if values is None else values.loc[i]
                label = f"{day.loc[i, 'dteday'].day} Jun" + fmt.format(value, x=x.loc[i])
                ax.annotate(label, xy, xytext=(dx, dy), textcoords="offset points",
                            ha="left" if dx > 0 else "right", va="center",
                            color="#1e293b", fontsize=15, weight="bold", zorder=7,
                            bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=colour, lw=1.8),
                            arrowprops=dict(arrowstyle="-", color=colour, lw=2, shrinkB=7))

    return (
        YEAR_COLORS,
        box_style,
        casual_color,
        chart_title,
        clean_axes,
        fit_slide,
        mark_fridays,
        registered_color,
        slate_ocean,
        text_slide,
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
    slate_ocean,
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

        cmap = slate_ocean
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
            "2011 Only": 0,
            "2012 Only": 1,
        },
        value="2011 Only",
        label="Select year:",
    )
    return (year_selector,)


@app.cell(hide_code=True)
def _(Line2D, Patch, Rectangle, chart_title, day, fit_slide, mo, plt, slate_ocean, year_selector):
    _year = year_selector.value
    _data = day[day["yr"] == _year]
    _calendar = (
        _data.assign(day_number=_data["dteday"].dt.day)
        .pivot(index="mnth", columns="day_number", values="cnt")
        .reindex(index=range(1, 13), columns=range(1, 32))
    )
    _cmap = slate_ocean.copy()
    _cmap.set_bad("white")
    _fig, _ax = plt.subplots(figsize=(16, 7))
    _fig.subplots_adjust(left=0.07, right=0.93, top=0.72, bottom=0.16)
    chart_title(
        _fig, f"Daily rentals in {2011 + _year}",
        "Darker blue means more rentals. A cross marks a date outside the month.",
        left=0.07,
    )
    # Keep one colour scale so a given rental count looks the same in either year.
    _image = _ax.imshow(_calendar, cmap=_cmap, aspect="auto", vmin=0, vmax=day["cnt"].max())
    # Make impossible dates unambiguous even in a greyscale projection.
    _missing_rows, _missing_cols = _calendar.isna().to_numpy().nonzero()
    _ax.scatter(_missing_cols, _missing_rows, marker="x", s=32, linewidths=1.3, color="#94a3b8")
    _ax.set_xticks(range(31), labels=range(1, 32))
    _months = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    _ax.set_yticks(range(12), labels=_months)
    _ax.set_xlabel("Day of month", fontsize=16, labelpad=12)
    _ax.spines[:].set_visible(False)
    _ax.set_xticks([x - 0.5 for x in range(32)], minor=True)
    _ax.set_yticks([y - 0.5 for y in range(13)], minor=True)
    _ax.grid(which="minor", color="white", linewidth=1.5)
    _ax.tick_params(which="both", length=0, labelsize=13, pad=6)

    _holidays = _data[_data["holiday"] == 1]
    _ax.scatter(
        _holidays["dteday"].dt.day - 1, _holidays["mnth"] - 1, s=48,
        facecolor="white", edgecolor="#1e293b", linewidth=1.2, zorder=6,
    )
    # The dates selected in Q3 differ by year. Draw each legend from the same dates.
    if _year == 0:
        _quiet, _busy = [(1, 27)], [(7, 4)]
    else:
        _quiet, _busy = [(10, 29), (4, 22)], [(9, 15), (3, 23)]
    _legend = []
    for _label, _dates, _colour in [
        ("Unusually quiet", _quiet, "#E09F3E"),
        ("Unusually busy", _busy, "#D1495B"),
    ]:
        _labels = []
        for _month, _date in _dates:
            _ax.add_patch(Rectangle((_date - 1.5, _month - 1.5), 1, 1, fill=False,
                                    edgecolor=_colour, linewidth=3.0, zorder=5))
            _labels.append(f"{_months[_month - 1]} {_date}")
        _legend.append(Patch(facecolor="none", edgecolor=_colour, linewidth=2.5,
                             label=f"{_label} ({', '.join(_labels)})"))
    _legend.append(Line2D([0], [0], marker="o", linestyle="none", markerfacecolor="white",
                          markeredgecolor="#1e293b", markersize=7, label="Official holiday"))
    _ax.legend(handles=_legend, loc="lower left", bbox_to_anchor=(0, 1.01),
               ncol=3, frameon=False, fontsize=14, borderaxespad=0)
    _cbar = _fig.colorbar(_image, ax=_ax, pad=0.02, fraction=0.035, format="{x:,.0f}")
    _cbar.set_label("Rentals per day", fontsize=15, labelpad=12)
    _cbar.outline.set_visible(False)
    _cbar.ax.tick_params(labelsize=12, length=0)
    mo.vstack([year_selector, fit_slide(_fig, slide=5, fill=0.73)])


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
def _(box_style, chart_title, clean_axes, day, fit_slide, group_dropdown, mo, plt):
    _column = group_dropdown.value
    _labels = {
        "season": ["Winter", "Spring", "Summer", "Fall"],
        "mnth": ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                 "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    }
    _groups = [_group["cnt"].to_numpy() for _, _group in day.groupby(_column)]
    _group_name = "season" if _column == "season" else "month"
    _fig, _ax = plt.subplots(figsize=(16, 8))
    _fig.subplots_adjust(left=0.10, right=0.98, top=0.79, bottom=0.12)
    chart_title(
        _fig, f"Daily rental distribution by {_group_name}",
        "Boxes show the middle 50% of days. Lines mark medians, orange diamonds mark means and dots mark outliers.",
    )
    _ax.boxplot(_groups, tick_labels=_labels[_column], widths=0.5, **box_style(mean="#E09F3E"))
    _ax.set_ylabel("Daily rental counts")
    _ax.set_ylim(bottom=0)
    clean_axes(_ax)
    mo.vstack([group_dropdown, fit_slide(_fig, slide=6, fill=0.73)])


@app.cell(hide_code=True)
def _(day, mo, text_slide):
    # Q3 compares all days. Pearson correlation of the ranks is Spearman correlation.
    _temp_c = 47 * day["temp"] - 8
    _count = day["cnt"]
    _r = _temp_c.corr(_count)
    _rho = _temp_c.rank().corr(_count.rank())
    text_slide("Temperature correlation", mo.md(rf"""
        **Pearson r = {_r:.2f}** measures the linear relationship between daily temperature and rentals.

        $$r = \frac{{\operatorname{{cov}}(T, C)}}{{\operatorname{{sd}}(T)\,\operatorname{{sd}}(C)}}$$

        **Spearman ρ = {_rho:.2f}** measures how consistently warmer days rank higher in rentals, even when the curve bends.

        $$\rho = \frac{{\operatorname{{cov}}(\operatorname{{rank}}(T), \operatorname{{rank}}(C))}}{{\operatorname{{sd}}(\operatorname{{rank}}(T))\,\operatorname{{sd}}(\operatorname{{rank}}(C))}}$$

        Here **T** is daily temperature in °C and **C** is the daily rental count.
        Both measures show a positive association. The pattern flattens above 30 °C, and days at the same temperature can have very different rental counts.
    """), 7)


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

    fit_slide(_fig_mnth, slide=8)


@app.cell
def _(YEAR_COLORS, chart_title, clean_axes, day, fit_slide, mark_fridays, plt, year):
    # Q4 masks only the plotted felt temperature on 17 Aug 2012, when all 24 readings
    # were zero. Neither the raw data nor the correlations are changed.
    _felt = (-16 + 66 * day["atemp"]).mask(day["dteday"] == "2012-08-17")
    _temps = [("Measured temperature", -8 + 47 * day["temp"]), ("Felt temperature", _felt)]
    _fig, _axes = plt.subplots(1, 2, figsize=(18, 9), sharex=True, sharey=True)
    _fig.subplots_adjust(left=0.10, right=0.98, top=0.76, bottom=0.15, wspace=0.08)
    chart_title(_fig, "Warmer days tend to be busier, but the relationship bends",
                "Measured and felt temperature show similar rental patterns.")
    for _i, (_ax, (_name, _values)) in enumerate(zip(_axes, _temps)):
        for _y, _color in YEAR_COLORS.items():
            _ax.scatter(_values[year == _y], day.loc[year == _y, "cnt"], s=33,
                        color=_color, alpha=0.65, linewidths=0, label=str(_y))
        _offsets = [(24, -58), (-100, 12)] if _i == 0 else None
        mark_fridays(_ax, _values, _offsets, fmt=" · {x:.1f}°C\n{:,.0f} rentals")
        _ax.set_title(_name, fontsize=18, color="#334155", pad=12)
        _ax.set_xlabel("°C")
        clean_axes(_ax)
    _axes[0].set_ylabel("Rentals per day")
    _axes[0].legend(loc="upper left", frameon=False, fontsize=15, markerscale=2)
    fit_slide(_fig, slide=9)


@app.cell
def _(YEAR_COLORS, chart_title, clean_axes, day, fit_slide, mark_fridays, plt, raw_weather_stats, year):
    # Both scatterplots compare the same years, middle 50% band and two Fridays.
    def weather_scatter(key, values, title, caption, xlabel, offsets, fmt, slide):
        fig, ax = plt.subplots(figsize=(16, 8.5))
        fig.subplots_adjust(left=0.10, right=0.97, top=0.75, bottom=0.16)
        stats = raw_weather_stats.loc[key]
        subtitle = "     ·     ".join(
            f"{y}    Pearson r = {stats.loc[y, 'Pearson r']:.2f}    Spearman ρ = {stats.loc[y, 'Spearman rho']:.2f}"
            for y in YEAR_COLORS
        )
        chart_title(fig, title, caption)
        fig.text(0.10, 0.82, subtitle, fontsize=15, color="#334155")
        q1, q3 = values.quantile([0.25, 0.75])
        ax.axvspan(q1, q3, color="#dce8f2", alpha=0.65, zorder=0, label="Middle 50% of days")
        for y, color in YEAR_COLORS.items():
            ax.scatter(values[year == y], day.loc[year == y, "cnt"], s=35,
                       color=color, alpha=0.65, linewidths=0, label=str(y))
        mark_fridays(ax, values, offsets, values, fmt)
        if key == "hum":
            zero_count = day.loc[day["hum"] == 0, "cnt"].iloc[0]
            ax.annotate("10 Mar 2011\nZero humidity retained", xy=(0, zero_count),
                        xytext=(6, 2600), fontsize=15, color="#334155",
                        arrowprops=dict(arrowstyle="->", color="#64748b"))
        ax.set(xlabel=xlabel, ylabel="Rentals per day", ylim=(0, 9500))
        clean_axes(ax)
        ax.legend(loc="upper left" if key == "hum" else "upper right", frameon=False,
                  fontsize=15, markerscale=2)
        return fit_slide(fig, slide)

    weather_scatter(
        "hum", 100 * day["hum"], "Daily humidity alone shows little consistent trend",
        "Busy and quiet days overlap across a wide range of humidity levels.",
        "Relative humidity (%)", [(75, 58), (-195, -58)], " · {:.0f}%", slide=10,
    )
    return (weather_scatter,)


@app.cell
def _(day, weather_scatter):
    weather_scatter(
        "windspeed", 67 * day["windspeed"], "Windier days tend to have fewer rentals",
        "The negative association is weak in both years.",
        "Wind speed (source value × 67, unit undocumented)", [(210, 35), (77, 47)], " · {:.1f}", slide=11,
    )


@app.cell
def _(box_style, chart_title, clean_axes, day, days, fit_slide, hour, mark_fridays, plt, year):
    _codes = {1: "Clear /\npartly cloudy", 2: "Mist /\ncloudy", 3: "Light\nrain / snow", 4: "Heavy\nrain / snow"}
    _fills = {2011: ("#f1f5f9", "#9299a3"), 2012: ("#8db5d1", "#1e293b")}
    _fig, _ax = plt.subplots(figsize=(16, 9))
    _fig.subplots_adjust(left=0.10, right=0.98, top=0.81, bottom=0.18)
    chart_title(_fig, "Days labelled rain or snow are much quieter",
                "Counts below each weather category show the number of days in 2011 and 2012, respectively.")
    _ticks = []
    for _i, (_code, _label) in enumerate(_codes.items()):
        _n = []
        for _shift, (_y, (_face, _edge)) in zip((-0.19, 0.19), _fills.items()):
            _values = day.loc[(day["weathersit"] == _code) & (year == _y), "cnt"]
            _n.append(len(_values))
            if len(_values):
                _ax.boxplot(_values, positions=[_i + _shift], widths=0.32, **box_style(_face, _edge))
        _ticks.append(f"{_label}\n(n={_n[0]}/{_n[1]})")
    # Both Fridays are in 2012, the right box of each pair.
    mark_fridays(_ax, day["weathersit"] - 1 + 0.19, [(70, 71), (43, 21)],
                 days["rain_hours"], "\n{:.0f} wet hours")
    _ax.set_xticks(range(len(_codes)), _ticks)
    _ax.text(3, day["cnt"].max() / 2, f"No day has this label.\nOnly {(hour['weathersit'] == 4).sum()} individual hours\nwere recorded in this group.",
             ha="center", va="center", fontsize=15, color="#475569")
    _ax.set(xlim=(-0.6, len(_codes) - 0.4), ylim=(0, 9400), ylabel="Rentals per day")
    for _y, (_face, _edge) in _fills.items():
        _ax.scatter([], [], marker="s", s=180, facecolor=_face, edgecolor=_edge, label=str(_y))
    _ax.legend(loc="upper right", frameon=False, fontsize=16)
    clean_axes(_ax)
    fit_slide(_fig, slide=12)


@app.cell
def _(YEAR_COLORS, chart_title, clean_axes, days, fit_slide, hour, mark_fridays, pd, plt):
    # The tail is sparse. In 2012 only one day had exactly 17 wet hours.
    _labels = ["0 (dry)", "1–2", "3–5", "6–9", "10+"]
    _bands = pd.cut(days["rain_hours"], [-1, 0, 2, 5, 9, 24], labels=_labels)
    _groups = days.groupby([_bands, "year"], observed=True)["cnt"]
    rain_means = _groups.mean().unstack("year")
    rain_counts = _groups.size().unstack("year")
    april_day = days.loc[days["dteday"] == "2012-04-22"].iloc[0]
    _april_x = _bands.cat.codes.loc[april_day.name]

    # Q4 checks for discussion. Keep the matched averages and the three Sundays off the chart.
    _temp_band = (days["temp_c"] // 5) * 5
    _dry = days["cnt"].where(days["rain_hours"] == 0)
    _benchmark = _dry.groupby([days["year"], _temp_band]).transform("mean")
    assert _benchmark.notna().all(), "A temperature band has no dry days in that year."
    _matched_dry = _benchmark.groupby([_bands, days["year"]], observed=True).mean().unstack("year")
    matched_gap = 1 - rain_means / _matched_dry

    _date = april_day["dteday"]
    _week = pd.Timedelta(days=7)
    _sundays = hour[hour["dteday"].isin([_date - _week, _date, _date + _week])]
    _wet = _sundays.loc[(_sundays["dteday"] == _date) & (_sundays["weathersit"] >= 3), "hr"]
    _start = _wet.min()
    assert len(_sundays) == 72 and _sundays.groupby("dteday")["hr"].nunique().min() == 24
    assert sorted(_wet) == list(range(_start, 24))
    april_before = _sundays[_sundays["hr"] < _start].groupby("dteday")["cnt"].sum()
    april_after = _sundays[_sundays["hr"] >= _start].groupby("dteday")["cnt"].sum()

    _fig, _ax = plt.subplots(figsize=(18, 9))
    _fig.subplots_adjust(left=0.10, right=0.97, top=0.81, bottom=0.19)
    chart_title(_fig, "Days with 10+ wet hours averaged about half as many rentals as dry days",
                "Circles show group averages. Counts under each group are days in 2011 / 2012.", size=24)
    _x = range(len(_labels))
    for _year, _color in YEAR_COLORS.items():
        _values = rain_means[_year]
        _ax.plot(_x, _values, color=_color, linestyle="--" if _year == 2011 else "-",
                 linewidth=3.5, marker="o", markersize=12, markeredgecolor="white",
                 markeredgewidth=1.5, label=f"{_year} average")
        for _i, _value in enumerate(_values):
            _pos = (0, 22) if _year == 2012 else (0, -22)
            if _year == 2011 and _i == 4:
                _pos = (-55, -10)
            _ax.annotate(f"{_value:,.0f}", (_i, _value), xytext=_pos,
                         textcoords="offset points", ha="center", va="center",
                         fontsize=17, weight="bold", color="#64748b" if _year == 2011 else _color)

    # The three special markers are individual days, distinct from the group averages.
    mark_fridays(_ax, _bands.cat.codes, [(-42, 48), (35, 0)])
    _ax.scatter(_april_x, april_day["cnt"], s=210, marker="D", facecolor="#16354f",
                edgecolor="white", linewidth=1.5, zorder=5)
    _ax.annotate(
        f"22 April 2012 (Q3)  ·  {april_day['rain_hours']} wet hours  ·  {april_day['cnt']:,} rentals",
        xy=(_april_x, april_day["cnt"]), xytext=(1.87, april_day["cnt"]),
        ha="center", va="center", fontsize=19, weight="bold", color="#1e293b",
        bbox=dict(boxstyle="round,pad=0.45", fc="#f1f5f9", ec="#bfd5e6"),
        arrowprops=dict(arrowstyle="->", color="#334155", lw=2, shrinkB=12),
    )
    _ticks = [f"{_label}\n{rain_counts.loc[_label, 2011]} / {rain_counts.loc[_label, 2012]} days"
              for _label in _labels]
    _ax.set_xticks(_x, _ticks)
    _ax.set_yticks(range(0, 8001, 1000))
    _ax.set(xlim=(-0.24, 4.24), ylim=(0, 8400),
            xlabel="Recorded hours of rain or snow per day", ylabel="Rentals per day")
    clean_axes(_ax)
    _ax.legend(loc="upper right", frameon=False, fontsize=16)
    fit_slide(_fig, slide=13)
    return april_after, april_before, april_day, matched_gap, rain_counts, rain_means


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

    fit_slide(_fig_weekday, slide=14)


@app.cell
def _(casual_color, chart_title, clean_axes, fit_slide, pd, plt, registered_color, yearly_user_sum):
    # Q2 counts rentals, so each column is a share of trips rather than of unique people.
    _by_year = yearly_user_sum.rename(index={0: "2011", 1: "2012"})
    _total = _by_year.sum().rename("Total").to_frame().T
    _counts = pd.concat([_total, _by_year])
    _pct = _counts.div(_counts.sum(axis=1), axis=0) * 100

    _fig, _ax = plt.subplots(figsize=(16, 8))
    _fig.subplots_adjust(left=0.10, right=0.97, top=0.75, bottom=0.12)
    chart_title(_fig, "Share of rentals by rider type", "Percentage of all trips across both years and in each year")
    _casual = _ax.bar(_pct.index, _pct["casual"], color=casual_color, width=0.58, label="Casual")
    _registered = _ax.bar(_pct.index, _pct["registered"], bottom=_pct["casual"],
                          color=registered_color, width=0.58, label="Registered")
    for _bars, _color in [(_casual, "#1e293b"), (_registered, "white")]:
        _ax.bar_label(_bars, fmt="%.1f%%", label_type="center", color=_color, fontsize=18, weight="bold")
    _ax.axvline(0.5, color="#94a3b8", linestyle="--", linewidth=1)
    _ax.set_ylabel("Share of rentals (%)")
    _ax.set_ylim(0, 100)
    clean_axes(_ax)
    _ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2, frameon=False, fontsize=15)
    fit_slide(_fig, slide=15)


@app.cell
def _(casual_color, chart_title, clean_axes, fit_slide, np, plt, registered_color, weekday_user_mean):
    # Use the same Monday–Sunday order as the preceding boxplots and the weekly heatmaps.
    _means = weekday_user_mean.reindex([1, 2, 3, 4, 5, 6, 0])
    _x = np.arange(7)
    _fig, _ax = plt.subplots(figsize=(16, 8))
    _fig.subplots_adjust(left=0.10, right=0.97, top=0.75, bottom=0.12)
    chart_title(_fig, "Daily rentals by day of week and rider type", "Average daily rentals in 2011 and 2012")
    _ax.bar(_x - 0.18, _means["casual"], width=0.36, color=casual_color, label="Casual")
    _ax.bar(_x + 0.18, _means["registered"], width=0.36, color=registered_color, label="Registered")
    _ax.set_xticks(_x, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    _ax.set_ylabel("Average daily rentals")
    clean_axes(_ax)
    _ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2, frameon=False, fontsize=15)
    fit_slide(_fig, slide=16)


@app.cell
def _(plot_weekly_heatmap):
    plot_weekly_heatmap(
        "cnt",
        "Weekly rental demand",
        commute=True,
        leisure=True,
        svg_name="weekly_demand_heatmap.svg",
        slide=17,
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

    fit_slide(_fig_hr, slide=18)


@app.cell
def _(plot_weekly_heatmap):
    plot_weekly_heatmap(
        "casual",
        "Weekly rental demand for casual riders",
        commute=False,
        leisure=True,
        svg_name="weekly_demand_heatmap_casual.svg",
        slide=19,
    )


@app.cell
def _(plot_weekly_heatmap):
    plot_weekly_heatmap(
        "registered",
        "Weekly rental demand for registered riders",
        commute=True,
        leisure=False,
        svg_name="weekly_demand_heatmap_registered.svg",
        slide=20,
    )


@app.cell
def _(casual_color, chart_title, clean_axes, fit_slide, hourly_user_mean, plt, registered_color):
    _fig, _ax = plt.subplots(figsize=(18, 9))
    _fig.subplots_adjust(left=0.10, right=0.97, top=0.80, bottom=0.15)
    chart_title(_fig, "Hourly rental demand by rider type", "Average rentals at each hour across all recorded days", size=28)
    for _group, _color, _style in [("casual", casual_color, "--"), ("registered", registered_color, "-")]:
        _ax.plot(
            hourly_user_mean.index, hourly_user_mean[_group], label=_group.title(),
            color=_color, linestyle=_style, linewidth=3, marker="o", markersize=8,
            markeredgecolor="white", markeredgewidth=1.2,
        )
    _ax.set_xticks(range(24), [f"{h:02d}" for h in range(24)])
    _ax.set(xlim=(-0.5, 23.5), xlabel="Hour of day", ylabel="Average hourly rentals")
    _ax.set_ylim(bottom=0)
    clean_axes(_ax, ticks=15)
    _ax.legend(loc="upper left", frameon=False, fontsize=16, ncol=2)
    fit_slide(_fig, slide=21)


@app.cell(hide_code=True)
def _(day, days, hour, mo, text_slide, year):
    # Every number on this slide is computed from the data shown in the plots
    _mean = day.groupby(year)["cnt"].mean()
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
    text_slide("Conclusion", mo.md(f"""
        - **Growth:** +~ 50% rentals per day in 2012 vs 2011
        - **Season:** busiest from {_month(_busy.min())} to {_month(_busy.max())}
        - **Time of day:** working days peak at {_work.loc[:12].idxmax():02d}:00 and {_work.loc[13:].idxmax():02d}:00, other days at midday
        - **Riders:** Ratio 4:1 registered: casual users; casual users mainly occupy the weekend usage, registered users mainly occupy the non-working days.
        - **Weather:** temperature matters most (r = {day["temp"].corr(day["cnt"]):.2f}); rain shows correlation but not as strong as temperature; humidity, windspeed barely shows any link to bike rentals.
        - **Most extreme days:** {_low["cnt"]:,} rentals (Hurricane Sandy, {_low["dteday"].day} {_low["dteday"]:%b %Y}) to {_high["cnt"]:,} ({_high["dteday"].day} {_high["dteday"]:%b %Y})
    """), 22)


if __name__ == "__main__":
    app.run()
