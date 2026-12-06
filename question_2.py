import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", layout_file="layouts/question_2.slides.json")


@app.cell
def _():
    import marimo as mo
    import matplotlib.pyplot as plt
    import pandas as pd
    import numpy as np
    import calendar

    return calendar, mo, pd, plt


@app.cell
def _(pd):
    data_day = pd.read_csv("day.csv")
    data_hour = pd.read_csv("hour.csv")
    return data_day, data_hour


@app.cell
def _(data_day, mo):
    summary = (
        data_day[["cnt", "registered", "casual"]]
        .agg(["sum", "mean", "median", "min", "max"])
        .T
        .astype({"sum": int, "median": int, "min": int, "max": int})
        .round({"mean": 2})
    )
    mo.md(f"""
    **Table 1**  
    *Descriptive Statistics for Daily Rentals*

    {summary.to_markdown(floatfmt=("", ".0f", ".2f", ".0f", ".0f", ".0f"))}
    """)
    return


@app.cell
def _(data_day, data_hour):
    year_data = (
        data_day
        .groupby("yr")[["casual", "registered"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )

    month_data = (
        data_day
        .groupby("mnth")[["casual", "registered"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )

    weekday_data = (
        data_day
        .groupby("weekday")[["casual", "registered"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )

    hour_data = (
        data_hour
        .groupby("hr")[["casual", "registered", "cnt"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )

    weathersit_data = (
        data_hour
        .groupby("weathersit")[["casual", "registered"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )
    return hour_data, month_data, weathersit_data, weekday_data, year_data


@app.cell
def _():
    casual_color = "#1a80bb"
    registered_color = "#ea801c"
    month_name = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return casual_color, month_name, registered_color


@app.cell
def _(casual_color, month_data, month_name, plt, registered_color):
    month_user_means = {
        "registered": month_data[('registered', 'mean')],
        "casual": month_data[('casual', 'mean')]
    }

    _fig, _ax = plt.subplots()

    _res = _ax.grouped_bar(month_user_means, tick_labels=month_name, group_spacing=1, colors=[registered_color, casual_color])
    # for _container in _res.bar_containers:
    #     _ax.bar_label(_container, padding=3)

    _ax.set_ylabel('Mean')
    _ax.set_title('Mean monthly usage by user group')

    plt.legend()
    plt.show()
    return


@app.cell
def _(calendar, casual_color, data_day, plt, registered_color):
    # _year_data = (
    #     data_day
    #     .groupby(["yr", "mnth"])[["casual", "registered"]]
    #     .agg(["mean", "median", "count", "sum"])
    #     .reset_index()
    # )

    # _month_user_means = {
    #     "registered": _year_data[('registered', 'mean')],
    #     "casual": _year_data[('casual', 'mean')]
    # }


    # _fig, _ax = plt.subplots()

    # _res = _ax.grouped_bar(_month_user_means, group_spacing=1, colors=[registered_color, casual_color])
    # # for _container in _res.bar_containers:
    # #     _ax.bar_label(_container, padding=3)

    # _ax.set_ylabel('Mean')
    # _ax.set_title('Mean monthly usage by user group')

    # plt.legend()
    # plt.show()

    _year_data = (
        data_day
        .groupby(["yr", "mnth"])[["casual", "registered"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )

    _month_user_means = {
        "registered": _year_data[("registered", "mean")],
        "casual": _year_data[("casual", "mean")],
    }

    # Month abbreviations for the groups (Jan … Dec, Jan … Dec)
    _tick_labels = [calendar.month_abbr[m] for m in _year_data["mnth"]]

    _fig, _ax = plt.subplots(figsize=(14, 5), layout="constrained")

    _res = _ax.grouped_bar(
        _month_user_means,
        tick_labels=_tick_labels,
        group_spacing=1,
        colors=[registered_color, casual_color],
    )

    # Value labels on the bars: rounded, small, vertical so they don't overlap
    for _container in _res.bar_containers:
        _ax.bar_label(_container, fmt="{:,.0f}", padding=2, rotation=90, fontsize=7)

    # Year labels under the month ticks + divider between the years
    _years = sorted(_year_data["yr"].unique())   # 0/1 in the bike-sharing data
    _n_months = 12
    for _i, _yr in enumerate(_years):
        _center = _i * _n_months + (_n_months - 1) / 2
        _ax.text(_center, -0.12, str(2011 + _yr),          # use str(_yr) if yr is already 2011/2012
                 transform=_ax.get_xaxis_transform(),
                 ha="center", va="top", fontsize=11, fontweight="bold")
        if _i > 0:
            _ax.axvline(_i * _n_months - 0.5, color="grey", lw=0.8, ls="--")

    _ax.margins(y=0.15)              # headroom so the rotated labels fit
    _ax.set_ylabel("Mean daily rentals")
    _ax.set_title("Mean monthly usage by user group")
    _ax.legend(loc="upper left")
    plt.show()
    return


@app.cell
def _(casual_color, month_data, month_name, plt, registered_color):
    fig_mnth, ax_mnth = plt.subplots(figsize=(8,6))
    ax_mnth.spines[['right', 'top']].set_visible(False)

    plt.plot(month_name, month_data[('registered', 'mean')], linestyle = "--", marker = "o", color = registered_color, label = "registered")
    plt.plot(month_name, month_data[('casual', 'mean')], linestyle = "--", marker = "o", color = casual_color, label = "casual")
    plt.xlabel("Months")
    plt.ylabel("Mean daily rental counts")
    plt.title("Mean daily rental counts among months between casual and registered users", fontsize = 15)
    plt.legend()
    ax_mnth.set_axisbelow(True) # Ensures grid lines are drawn below other elements
    ax_mnth.grid(color='gray', linestyle='--', linewidth=0.5)
    plt.show()
    return


@app.cell
def _(casual_color, plt, registered_color, weekday_data):
    user_means = {
        "registered": weekday_data[('registered', 'mean')],
        "casual": weekday_data[('casual', 'mean')]
    }


    _fig, _ax = plt.subplots()

    _res = _ax.grouped_bar(user_means, tick_labels = ["Sun","Mon", "Tue", "Wed", "Thu", "Fri", "Sat"], group_spacing=1, colors=[registered_color, casual_color])
    # for _container in _res.bar_containers:
    #     _ax.bar_label(_container, padding=3)

    _ax.set_ylabel('Mean')
    _ax.set_title('Mean weekday usage by user group')

    plt.show()
    return


@app.cell
def _(casual_color, hour_data, plt, registered_color):
    hour_user_means = {
        "registered": hour_data[('registered', 'mean')],
        "casual": hour_data[('casual', 'mean')]
    }


    _fig, _ax = plt.subplots()

    _res = _ax.grouped_bar(hour_user_means, tick_labels=range(0,24), group_spacing=1, colors=[registered_color, casual_color])
    # for _container in _res.bar_containers:
    #     _ax.bar_label(_container, padding=3)

    _ax.set_ylabel('Mean')
    _ax.set_title('Mean hourly usage by user group')
    _ax.legend()

    plt.show()
    return


@app.cell
def _(hour_data, plt):
    fig_hr, ax_hr = plt.subplots(figsize=(8,6))
    ax_hr.spines[['right', 'top']].set_visible(False)

    plt.plot(range(0, 24), hour_data[('registered', 'mean')], linestyle = "--", marker = "o", label = 'registered')
    plt.plot(range(0, 24), hour_data[('casual', 'mean')], linestyle = "--", marker = "o", label = 'casual')
    plt.xlabel("Hours")
    plt.ylabel("Mean hourly rental counts")
    plt.title("Mean hourly rental counts", fontsize = 15)
    ax_hr.set_axisbelow(True)
    ax_hr.grid(color='gray', linestyle='--', linewidth=0.5)
    plt.legend()
    plt.show()
    return


@app.cell
def _(casual_color, plt, registered_color, weathersit_data):
    weathersit_user_means = {
        "registered": weathersit_data[('registered', 'mean')],
        "casual": weathersit_data[('casual', 'mean')]
    }


    _fig, _ax = plt.subplots()

    _res = _ax.grouped_bar(weathersit_user_means, tick_labels=weathersit_data['weathersit'].unique(), group_spacing=1, colors=[registered_color, casual_color])
    for _container in _res.bar_containers:
        _ax.bar_label(_container, padding=3)

    _ax.set_ylabel('Mean')
    _ax.set_title('Mean weahtercondition usage by user group')
    _ax.legend(loc='upper left', ncols=3)

    plt.show()
    return


@app.cell
def _(casual_color, data_day, plt, registered_color):
    total_registered_counts = data_day[["registered", "casual"]].agg("sum")
    total_counts = total_registered_counts["registered"] + total_registered_counts["casual"]

    _casual_pct = total_registered_counts["casual"] / total_counts * 100
    _registered_pct = total_registered_counts["registered"] / total_counts * 100

    _fig, _ax = plt.subplots()
    _b1 = _ax.bar(["Total"], [_casual_pct], label="casual", color=casual_color)
    _b2 = _ax.bar(["Total"], [_registered_pct], bottom=[_casual_pct], label="registered", color=registered_color)

    _ax.bar_label(_b1, fmt="%.1f%%", label_type="center", color="white")
    _ax.bar_label(_b2, fmt="%.1f%%", label_type="center", color="white")

    _ax.set_ylabel("Percentage (%)")
    _ax.set_ylim(0, 100)
    _ax.set_title("Group percentage")
    _ax.legend()

    plt.show()
    return


@app.cell
def _(calendar, casual_color, data_day, plt, registered_color):
    # groups = ["2011", "2012"]
    # registerd_counts = year_data[('registered', 'sum')].sort_index()
    # casual_counts = year_data[('casual', 'sum')].sort_index()

    # totals = registerd_counts + casual_counts
    # registered_pct = registerd_counts / totals * 100
    # casual_pct = casual_counts / totals * 100

    # _fig, _ax = plt.subplots()
    # _b1 = _ax.bar(groups, casual_pct, label="casual", color=casual_color)
    # _b2 = _ax.bar(groups, registered_pct, bottom=casual_pct, label="registered", color=registered_color)

    # _ax.bar_label(_b1, fmt="%.1f%%", label_type="center", color="white")
    # _ax.bar_label(_b2, fmt="%.1f%%", label_type="center", color="white")

    # _ax.set_ylabel("Percentage (%)")
    # _ax.set_ylim(0, 100)
    # _ax.set_title("Group percentage per year")
    # _ax.legend()

    # plt.show()

    _year_data = (
        data_day
        .groupby(["yr", "mnth"])[["casual", "registered"]]
        .agg(["mean", "median", "count", "sum"])
        .reset_index()
    )

    _month_user_means = {
        "registered": _year_data[("registered", "mean")],
        "casual": _year_data[("casual", "mean")],
    }

    # Month abbreviations for the groups (Jan … Dec, Jan … Dec)
    _tick_labels = [calendar.month_abbr[m] for m in _year_data["mnth"]]

    _fig, _ax = plt.subplots(figsize=(14, 5), layout="constrained")

    _res = _ax.grouped_bar(
        _month_user_means,
        tick_labels=_tick_labels,
        group_spacing=1,
        colors=[registered_color, casual_color],
    )

    # Value labels on the bars: rounded, small, vertical so they don't overlap
    for _container in _res.bar_containers:
        _ax.bar_label(_container, fmt="{:,.0f}", padding=2, rotation=90, fontsize=7)

    # Year labels under the month ticks + divider between the years
    _years = sorted(_year_data["yr"].unique())   # 0/1 in the bike-sharing data
    _n_months = 12
    for _i, _yr in enumerate(_years):
        _center = _i * _n_months + (_n_months - 1) / 2
        _ax.text(_center, -0.12, str(2011 + _yr),          # use str(_yr) if yr is already 2011/2012
                 transform=_ax.get_xaxis_transform(),
                 ha="center", va="top", fontsize=11, fontweight="bold")
        if _i > 0:
            _ax.axvline(_i * _n_months - 0.5, color="grey", lw=0.8, ls="--")

    _ax.margins(y=0.15)              # headroom so the rotated labels fit
    _ax.set_ylabel("Mean daily rentals")
    _ax.set_title("Mean monthly usage by user group")
    _ax.legend(loc="upper left")
    plt.show()
    return


@app.cell
def _(casual_color, data_day, pd, plt, registered_color, year_data):
    yearly = pd.DataFrame(
        {
            "casual": year_data[("casual", "sum")].sort_index().values,
            "registered": year_data[("registered", "sum")].sort_index().values,
        },
        index=["2011", "2012"],
    )

    total = data_day[["casual", "registered"]].sum().rename("Total").to_frame().T
    counts = pd.concat([total, yearly])

    pct = counts.div(counts.sum(axis=1), axis=0) * 100

    _fig, _ax = plt.subplots()
    _b1 = _ax.bar(pct.index, pct["casual"], label="casual", color=casual_color)
    _b2 = _ax.bar(pct.index, pct["registered"], bottom=pct["casual"],
                  label="registered", color=registered_color)

    _ax.bar_label(_b1, fmt="%.1f%%", label_type="center", color="white")
    _ax.bar_label(_b2, fmt="%.1f%%", label_type="center", color="white")

    _ax.axvline(0.5, color="grey", linestyle="--", linewidth=1)

    _ax.set_ylabel("Percentage (%)")
    _ax.set_ylim(0, 100)
    _ax.set_title("Group percentage: total and per year")
    _ax.legend()
    plt.tight_layout()
    plt.show()
    return


@app.cell
def _(casual_color, data_day, plt, registered_color):
    workingday_data = (
        data_day
        .groupby("workingday")[["casual", "registered"]]
        .agg(["mean"])
        .reset_index()
    )

    print(workingday_data)

    data_g1_subA = data_day[data_day["workingday"]  == 1]["registered"]
    data_g1_subB = data_day[data_day["workingday"]  == 1]["casual"]
    data_g2_subA = data_day[data_day["workingday"]  == 0]["registered"]
    data_g2_subB = data_day[data_day["workingday"]  == 0]["casual"]

    fig, ax = plt.subplots(figsize=(8, 5))

    pos_subA = [1, 4]
    pos_subB = [2, 5]

    bp1 = ax.boxplot(
        [
            data_g1_subB, data_g2_subB
        ],
        positions=pos_subA,
        widths=0.6,
        patch_artist=True,
        boxprops=dict(facecolor=casual_color),
    )

    bp2 = ax.boxplot(
        [
                    data_g1_subA, data_g2_subA
        ], 
        positions=pos_subB,
        widths=0.6,
        patch_artist=True,
        boxprops=dict(facecolor=registered_color),
    )

    ax.set_xticks([1.5, 4.5])
    ax.set_xticklabels(["Workingday", "Non workingday"])

    ax.legend([bp1["boxes"][0], bp2["boxes"][0]], ["casual", "registered"])

    ax.set_title("Grouped Boxplot in Matplotlib")
    plt.show()
    return (
        data_g1_subA,
        data_g1_subB,
        data_g2_subA,
        data_g2_subB,
        pos_subA,
        pos_subB,
    )


@app.cell
def _(
    casual_color,
    data_g1_subA,
    data_g1_subB,
    data_g2_subA,
    data_g2_subB,
    plt,
    pos_subA,
    pos_subB,
    registered_color,
):
    _fig, _ax = plt.subplots(figsize=(8, 5))

    _pos_subA = [1, 2]
    _pos_subB = [4, 5]

    _bp1 = _ax.boxplot(
        [
            data_g1_subB, data_g1_subA
        ],
        positions=pos_subA,
        widths=0.6,
        patch_artist=True,
        boxprops=dict(facecolor=casual_color),
    )

    _bp2 = _ax.boxplot(
        [
                    data_g2_subB, data_g2_subA
        ], 
        positions=pos_subB,
        widths=0.6,
        patch_artist=True,
        boxprops=dict(facecolor=registered_color),
    )

    _ax.set_xticks([1.5, 4.5])
    _ax.set_xticklabels(["casual", "registered"])

    _ax.legend([_bp1["boxes"][0], _bp2["boxes"][0]], ["workingday", "non workingday"])

    _ax.set_title("Grouped Boxplot in Matplotlib")
    plt.show()
    return


@app.cell
def _(casual_color, data_day, plt, registered_color):
    _fig, _ax = plt.subplots()

    _scale = 10
    _alpha = 0.6

    _ax.scatter(data_day["atemp"], data_day["registered"], c=registered_color, s=_scale, label="registered",
                   alpha=_alpha, edgecolors='none')
    _ax.scatter(data_day["atemp"], data_day["casual"], c=casual_color, s=_scale, label="casual",
                   alpha=_alpha, edgecolors='none')
    _ax.legend()
    _ax.grid(True)
    _ax.set_ylabel("Count")
    _ax.set_xlabel("Temperature")
    _ax.set_title("Rentals vs. Temparture by group")
    plt.show()
    return


if __name__ == "__main__":
    app.run()
