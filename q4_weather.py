import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium", layout_file="layouts/q4_weather.slides.json")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(day, hour, mo):
    _wet_days = int(((hour["weathersit"] >= 3).groupby(hour["dteday"]).sum() > 0).sum())
    mo.md(f"""
    # **Weather and rentals: what a daily average hides**

    **{(day['weathersit'] == 3).sum()} days labelled rain/snow. {_wet_days} days with at least one recorded rainy/snowy hour.**

    We follow temperature, felt temperature, humidity, wind and weather category from days to hours, then connect weather to unusually quiet days.

    Capital Bikeshare, 2011–2012 · {len(day)} days · {len(hour):,} recorded hours.

    All results describe associations between recorded weather and rental events.
    """)
    return


@app.cell
def _():
    # Import some libraries
    # ---------------------
    import pandas as pd
    import matplotlib.pyplot as plt

    # same colours and chart style as question 1
    YEAR_COLORS = {2011: "#1f77b4", 2012: "#d95f02"}
    plt.rcParams.update({
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True,
        "grid.color": "gray", "grid.linestyle": "--", "grid.linewidth": 0.5,
        "axes.titlesize": 30, "axes.titlepad": 20, "figure.titlesize": 30,
        "axes.labelsize": 20, "axes.labelpad": 20,
        "xtick.labelsize": 20, "ytick.labelsize": 20, "legend.fontsize": 20,
    })
    return YEAR_COLORS, pd, plt


@app.cell(hide_code=True)
def _(day, hour, mo):
    mo.md(f"""
    ## **EDA: all recorded weather variables**

    The five weather columns are `temp`, `atemp`, `hum`, `windspeed` and `weathersit`. We retain all {len(day)} daily rows and all {len(hour):,} hourly rows. Dates, years, months, seasons, weekday, holiday, working-day status and hour provide context; `cnt`, `casual` and `registered` count rentals.

    The four plots below show unmodified daily observations. Display conversions follow the [UCI definitions](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset): temperature −8 + 47×temp, felt temperature −16 + 66×atemp, humidity 100×hum, wind 67×windspeed. The physical wind unit is undocumented.

    **Scope:** these files do not measure rainfall amount, exact rain duration, wind gusts/direction, road conditions, bike availability or trip purpose. A weather code combines conditions such as rain and snow; it does not separate their effects.

    **Reading the statistics:** Pearson **r** measures linear association; Spearman **ρ** measures monotonic association using ranks. Both range from −1 to 1. Neither establishes causation, and a single coefficient can miss a curved relationship. Coefficients here are descriptive; no independence-based p-values are claimed for neighbouring days/hours.
    """)
    return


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


@app.cell(hide_code=True)
def _(hour_check, mo):
    mo.md(f"""
    ### ***day.csv or hour.csv?***

    day.csv is hour.csv added up per day. On all {hour_check['days where cnt = sum of the hours']} days the daily count is the sum of the hourly counts, and the continuous daily weather columns are means of the recorded hours (the largest difference is {hour_check['largest difference in the weather columns']}, just rounding). For this first look we use day.csv, one row per day, so that the time of day, like the commuting peaks, does not get in the way. For the story in the second part we also go back to hour.csv, because the weather changes within a day.

    What the daily file hides: hour.csv misses {hour_check['missing hours']} hours, so {hour_check['days with fewer than 24 hours']} daily totals cover fewer than 24 hours, and one weather code per day hides changes within the day ({hour_check['clear or misty days with a rain hour']} of the {hour_check['clear or misty days']} clear or misty days have at least one hour of rain or snow).
    """)
    return


@app.cell
def _(day, hour, pd):
    # add hour.csv up per day and compare it with day.csv
    _daily = hour.groupby("dteday").agg(
        hours=("hr", "size"), cnt=("cnt", "sum"), rain_hours=("weathersit", lambda s: (s >= 3).sum()),
        temp=("temp", "mean"), atemp=("atemp", "mean"), hum=("hum", "mean"), windspeed=("windspeed", "mean"),
    )
    _day = day.set_index("dteday")
    _weather = ["temp", "atemp", "hum", "windspeed"]
    hour_check = pd.Series({
        "days in day.csv": len(day),
        "days where cnt = sum of the hours": int((_daily["cnt"] == _day["cnt"]).sum()),
        "largest difference in the weather columns": f"{(_daily[_weather] - _day[_weather]).abs().max().max():.0e}",
        "missing hours": 24 * len(day) - len(hour),
        "days with fewer than 24 hours": int((_daily["hours"] < 24).sum()),
        "hours recorded on 2012-10-29": int(_daily.loc["2012-10-29", "hours"]),
        "clear or misty days": int((_day["weathersit"] <= 2).sum()),
        "clear or misty days with a rain hour": int(((_day["weathersit"] <= 2) & (_daily["rain_hours"] > 0)).sum()),
    }, dtype=object)
    hour_check
    return (hour_check,)


@app.cell
def _(day, mo, pd, year):
    # Raw daily correlations within each year: no rows removed, no SciPy dependency.
    # Pearson correlation of average ranks is Spearman, including tied observations.
    _rows = []
    for _variable in ["temp", "atemp", "hum", "windspeed"]:
        for _year in [2011, 2012]:
            _pairs = day.loc[year == _year, [_variable, "cnt"]]
            _rows.append({"variable": _variable, "year": _year, "days": len(_pairs),
                          "Pearson r": _pairs[_variable].corr(_pairs["cnt"]),
                          "Spearman rho": _pairs[_variable].rank().corr(_pairs["cnt"].rank())})
    raw_weather_stats = pd.DataFrame(_rows).set_index(["variable", "year"])
    mo.vstack([mo.md("### Raw daily associations, within each year\nAll recorded values are retained, including flagged readings. Weather category is compared with boxplots, not treated as a continuous numeric scale."),
               raw_weather_stats.round(3)])
    return (raw_weather_stats,)


@app.cell
def _(day, year):
    # rentals per day, for each year
    day.groupby(year.rename("year"))["cnt"].agg(["mean", "median", "std", "min", "max"]).round().astype(int)
    return


@app.cell
def _(day):
    # measured temperature in °C
    (-8 + 47 * day["temp"]).agg(["mean", "median", "std", "min", "max"]).round(1)
    return


@app.cell
def _(day):
    # felt temperature in °C
    (-16 + 66 * day["atemp"]).agg(["mean", "median", "std", "min", "max"]).round(1)
    return


@app.cell
def _(day):
    # relative humidity in %
    (100 * day["hum"]).agg(["mean", "median", "std", "min", "max"]).round(1)
    return


@app.cell
def _(day):
    # wind speed (67 * windspeed, the unit is not documented)
    (67 * day["windspeed"]).agg(["mean", "median", "std", "min", "max"]).round(1)
    return


@app.cell
def _(day, pd):
    # days per weather code: 1 clear, 2 mist, 3 light rain or snow, 4 heavy rain
    _days = day["weathersit"].value_counts().reindex([1, 2, 3, 4], fill_value=0)
    pd.DataFrame({"days": _days, "share (%)": (100 * _days / len(day)).round(1)})
    return


@app.cell
def _(day, pd):
    # days that stand out: humidity 0, felt temperature far from the measured one, almost no rentals
    _temp, _atemp = -8 + 47 * day["temp"], -16 + 66 * day["atemp"]
    _odd = (day["hum"] == 0) | ((_atemp - _temp).abs() > 15) | (day["cnt"] < 100)
    pd.DataFrame({
        "date": day["dteday"].dt.date, "temp (°C)": _temp.round(1),
        "atemp (°C)": _atemp.round(1) + 0.0,  # + 0.0 shows -0.0 as 0.0
        "humidity (%)": (100 * day["hum"]).round(1), "weathersit": day["weathersit"], "cnt": day["cnt"],
    })[_odd]
    return


@app.cell
def _(day, mo, year):
    _mean = day.groupby(year)["cnt"].mean()
    mo.md(f"""
    ### **Observations to keep in mind**

    - Average daily rentals are {_mean[2012] / _mean[2011] - 1:.0%} higher in 2012, so comparisons distinguish years.
    - Humidity is recorded as zero on 10 March 2011. Felt temperature on 17 August 2012 differs sharply from measured temperature. These observations are retained in raw EDA and flagged for checking.
    - The 22 rentals on 29 October 2012 cover only one recorded hour. A quiet total can reflect incomplete operation/coverage as well as changes in demand.
    - Daily weather code 3 has 15 days in 2011 and only 6 in 2012; code 4 appears only in three hourly rows. Small groups need visible sample sizes.
    """)
    return


@app.cell
def _(YEAR_COLORS, day, mo, plt, raw_weather_stats, year):
    _temps = {"temp": ("Measured temperature", -8 + 47 * day["temp"]),
              "atemp": ("Felt temperature", -16 + 66 * day["atemp"])}
    _fig, _axes = plt.subplots(1, 2, figsize=(18, 9), sharex=True, sharey=True)
    for _ax, (_variable, (_name, _values)) in zip(_axes, _temps.items()):
        for _y, _color in YEAR_COLORS.items():
            _ax.scatter(_values[year == _y], day.loc[year == _y, "cnt"], s=30,
                        color=_color, alpha=0.6, linewidths=0, label=str(_y))
        _stats = raw_weather_stats.loc[_variable]
        _ax.text(0.98, 0.04, "\n".join(f"{_y}: r {_stats.loc[_y, 'Pearson r']:.2f}; ρ {_stats.loc[_y, 'Spearman rho']:.2f}" for _y in YEAR_COLORS),
                 transform=_ax.transAxes, ha="right", fontsize=17,
                 bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": "#cccccc", "alpha": 0.9})
        _ax.set_title(_name, fontsize=20)
        _ax.set_xlabel("°C")
    _flag = day["dteday"] == "2012-08-17"
    _axes[1].annotate("17 Aug 2012\nflagged felt-temperature reading",
                      xy=((-16 + 66 * day.loc[_flag, "atemp"]).iloc[0], day.loc[_flag, "cnt"].iloc[0]),
                      xytext=(0.04, 0.94), textcoords="axes fraction", fontsize=17, va="top",
                      arrowprops={"arrowstyle": "->", "color": "#555555"},
                      bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#cccccc", "alpha": 0.9})
    _axes[0].set_ylabel("Rentals per day")
    _axes[0].legend(loc="upper left", markerscale=2)
    _fig.suptitle("Warmer days tend to be busier, but the relationship bends")
    _fig.tight_layout()
    plt.close(_fig)
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 2))", "margin": "0 auto"}),
        mo.md(f"Strong positive association in both years. Felt temperature adds nothing new: r = {day['temp'].corr(day['atemp']):.2f} with measured temperature."),
    ])
    return


@app.cell(hide_code=True)
def _(day, mo, raw_weather_stats, year):
    _t = raw_weather_stats.loc["temp"]
    _mean = day.groupby(year)["cnt"].mean()
    mo.md(f"""
    #### **Interpretation and script · slide 1: temperature** (≈ 45 s)

    > "We start with temperature. Each dot is one day, blue 2011, orange 2012. Pearson r, how close the points lie to a straight line, is {_t.loc[2011, 'Pearson r']:.2f} and {_t.loc[2012, 'Pearson r']:.2f}. Spearman ρ only uses the ranking (is a warmer day also a busier day?) and is almost the same, {_t.loc[2011, 'Spearman rho']:.2f} and {_t.loc[2012, 'Spearman rho']:.2f}: a strong, consistent association. **[Point at the warm end]** But at the warm end the cloud stops rising; chart 5 checks this bend. **[Right panel]** Felt temperature correlates {day['temp'].corr(day['atemp']):.2f} with temperature, so it adds nothing new. Careful: warm days are also summer days, so r also contains the season."

     the orange cloud lies higher because 2012 is busier overall ({_mean[2012] / _mean[2011] - 1:+.0%} rentals per day, Q1), so the years are kept apart. The 17 Aug 2012 felt-temperature reading is flagged and kept.
    """)
    return


@app.cell
def _(YEAR_COLORS, day, mo, plt, raw_weather_stats, year):
    _hum = 100 * day["hum"]
    _fig, _ax = plt.subplots(figsize=(12, 9))
    _q1, _q3 = _hum.quantile([0.25, 0.75])
    _ax.axvspan(_q1, _q3, color="#768493", alpha=0.10, zorder=0, label="Middle 50% of days")
    for _y, _color in YEAR_COLORS.items():
        _ax.scatter(_hum[year == _y], day.loc[year == _y, "cnt"], s=30,
                    color=_color, alpha=0.6, linewidths=0, label=str(_y))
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
    _fig.tight_layout()
    plt.close(_fig)
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 4 / 3))", "margin": "0 auto"}),
        mo.md("Humidity alone does not separate busy from quiet days; humid days are often rainy days."),
    ])
    return


@app.cell(hide_code=True)
def _(checks, day, days, mo, raw_weather_stats):
    _h = raw_weather_stats.loc["hum"]
    _q1, _q3 = (100 * day["hum"]).quantile([0.25, 0.75])
    _with_rain = {_y: _part["hum_pct"].corr(_part["rain_hours"]) for _y, _part in days.groupby("year")}
    _r = checks["Pearson r"]
    mo.md(f"""
    #### **Interpretation and script · slide 2: humidity** (≈ 35 s)

    > "On its own, humidity tells us almost nothing: r is {_h.loc[2011, 'Pearson r']:.2f} and {_h.loc[2012, 'Pearson r']:.2f}, ρ {_h.loc[2011, 'Spearman rho']:.2f} and {_h.loc[2012, 'Spearman rho']:.2f}. **[Grey band]** Half of all days lie in this band, busy and quiet alike. But humid days are often rainy days: humidity correlates {_with_rain[2011]:.2f} and {_with_rain[2012]:.2f} with the number of rainy hours. Against the same weekday a week before and after, more humid days are quieter, r {_r[('humidity (all days)', 2011)]:.2f} and {_r[('humidity (all days)', 2012)]:.2f}, but with dry days only this is no longer consistent: {_r[('humidity (dry comparison)', 2011)]:+.2f} and {_r[('humidity (dry comparison)', 2012)]:+.2f}. So humidity matters mainly together with rain."

    **If asked:** the grey band is {_q1:.0f}–{_q3:.0f} % humidity. The zero reading on 10 Mar 2011 is kept and flagged. "Dry" means no rainy hour on the day and on both comparison days (tables at the end of the notebook).
    """)
    return


@app.cell
def _(YEAR_COLORS, day, mo, plt, raw_weather_stats, year):
    _wind = 67 * day["windspeed"]
    _fig, _ax = plt.subplots(figsize=(12, 9))
    _q1, _q3 = _wind.quantile([0.25, 0.75])
    _ax.axvspan(_q1, _q3, color="#768493", alpha=0.10, zorder=0, label="Middle 50% of days")
    for _y, _color in YEAR_COLORS.items():
        _ax.scatter(_wind[year == _y], day.loc[year == _y, "cnt"], s=30,
                    color=_color, alpha=0.6, linewidths=0, label=str(_y))
    _stats = raw_weather_stats.loc["windspeed"]
    _ax.text(0.98, 0.76, "\n".join(f"{_y}: r {_stats.loc[_y, 'Pearson r']:.2f}; ρ {_stats.loc[_y, 'Spearman rho']:.2f}" for _y in YEAR_COLORS),
             transform=_ax.transAxes, ha="right", va="top", fontsize=17,
             bbox={"boxstyle": "round,pad=0.35", "fc": "white", "ec": "#cccccc", "alpha": 0.9})
    _ax.set(title="Windier days tend to have fewer rentals", xlabel="Wind (67 × source value; unit undocumented)", ylabel="Rentals per day")
    # legend top right: the top left holds many calm, busy 2012 days
    _ax.legend(loc="upper right", markerscale=2)
    _fig.tight_layout()
    plt.close(_fig)
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 4 / 3))", "margin": "0 auto"}),
        mo.md("Weak negative association in both years: wind is at most a secondary signal."),
    ])
    return


@app.cell(hide_code=True)
def _(checks, day, mo, raw_weather_stats):
    _w = raw_weather_stats.loc["windspeed"]
    _by_month = (67 * day["windspeed"]).groupby(day["mnth"]).mean()
    _r = checks["Pearson r"]
    mo.md(f"""
    #### **Interpretation and script · slide 3: wind** (≈ 30 s)

    > "Wind shows a weak negative association, the same in both years: r {_w.loc[2011, 'Pearson r']:.2f} and {_w.loc[2012, 'Pearson r']:.2f}, ρ {_w.loc[2011, 'Spearman rho']:.2f} and {_w.loc[2012, 'Spearman rho']:.2f}. Wind is strongest from February to April and weakest from July to September, so it overlaps with the season. Against the same weekday a week before and after, r is {_r[('wind (all days)', 2011)]:.2f} and {_r[('wind (all days)', 2012)]:.2f}, and with dry days only it is not consistent: {_r[('wind (dry comparison)', 2011)]:+.2f} and {_r[('wind (dry comparison)', 2012)]:+.2f}. So wind is at most a secondary signal."

    **If asked:** mean wind is about {_by_month.loc[[2, 3, 4]].mean():.0f} in February–April and {_by_month.loc[[7, 8, 9]].mean():.0f} in July–September. The wind unit is not documented in the dataset, so only the direction and strength of the association are interpreted.
    """)
    return


@app.cell
def _(day, hour, mo, plt, year):
    # day.csv only has codes 1 to 3, code 4 (heavy rain) only shows up in a few hours of hour.csv
    _codes = {1: "Clear / partly cloudy", 2: "Mist / cloudy", 3: "Light rain / snow"}
    # box style of question 1, with a pale fill per year (2011 blue, 2012 orange)
    _fills = {2011: ("#dbeafe", "#4b78a8"), 2012: ("#fde0c5", "#d95f02")}
    _fig, _ax = plt.subplots(figsize=(12, 9))
    _ticks = []
    for _i, (_code, _label) in enumerate(_codes.items()):
        _n = []
        for _shift, (_y, (_face, _edge)) in zip((-0.19, 0.19), _fills.items()):
            _values = day.loc[(day["weathersit"] == _code) & (year == _y), "cnt"]
            _n.append(len(_values))
            _ax.boxplot(_values, positions=[_i + _shift], widths=0.32, patch_artist=True, showmeans=True,
                        boxprops={"facecolor": _face, "edgecolor": _edge},
                        meanprops={"marker": "D", "markerfacecolor": "#d95f02", "markeredgecolor": "white",
                                   "markersize": 7},
                        medianprops={"color": "#1f2937", "linewidth": 2},
                        whiskerprops={"color": "#64748b"}, capprops={"color": "#64748b"},
                        flierprops={"marker": "o", "markerfacecolor": "#94a3b8", "markeredgecolor": "none",
                                    "markersize": 4, "alpha": 0.6})
        _ticks.append(f"{_label}\n(n={_n[0]}/{_n[1]})")
    _ax.set_xticks(range(len(_codes)), _ticks)
    _ax.set_xlim(-0.6, len(_codes) - 0.4)
    _ax.grid(axis="x", visible=False)
    for _y, (_face, _edge) in _fills.items():
        _ax.scatter([], [], marker="s", s=200, facecolor=_face, edgecolor=_edge, label=str(_y))
    _ax.legend(loc="upper right")
    _ax.set(title="Rain/snow-labelled days are much quieter", ylabel="Rentals per day",
            xlabel="Weather category")
    _fig.tight_layout()
    plt.close(_fig)
    _wet_days = int(((hour["weathersit"] >= 3).groupby(hour["dteday"]).sum() > 0).sum())
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 4 / 3))", "margin": "0 auto"}),
        mo.md(f"Only {(day['weathersit'] == 3).sum()} days carry the rain/snow label, but hour.csv records rain or snow on {_wet_days} days, mostly inside 'clear' or 'misty' days."),
    ])
    return


@app.cell(hide_code=True)
def _(day, days, mist_check, mo, year):
    _rho = {_y: _part["weathersit"].rank().corr(_part["cnt"].rank()) for _y, _part in day.groupby(year)}
    _median = day.groupby([year, "weathersit"])["cnt"].median()
    _misty = days[days["weathersit"] == 2]
    _m = mist_check["mean level"]
    mo.md(f"""
    #### **Interpretation and script · slide 4: weather label** (≈ 45 s)

    > "day.csv gives each day one weather label. The labels are ordered categories, so Spearman fits better than Pearson: ρ is {_rho[2011]:.2f} and {_rho[2012]:.2f}, weak to moderate. **[Right boxes]** Rain/snow days are much quieter, median {_median[(2011, 3)]:,.0f} against {_median[(2011, 1)]:,.0f} on clear days in 2011, but only {(day['weathersit'] == 3).sum()} days carry this label. **[Middle boxes]** Misty days are {1 - _median[(2011, 2)] / _median[(2011, 1)]:.0%} and {1 - _median[(2012, 2)] / _median[(2012, 1)]:.0%} lower. The catch: hour.csv records rain on {(days['rain_hours'] > 0).sum()} days, including {(_misty['rain_hours'] > 0).sum()} of the {len(_misty)} misty days. Without any rainy hour, misty and clear days are almost equally busy. So the label hides most of the rain, which is why we count rainy hours next."

    **If asked:** on days without rainy hours, misty and clear days reach {_m[(2011, 2)]:.0f} and {_m[(2011, 1)]:.0f} % of the year's average day in 2011, {_m[(2012, 2)]:.0f} and {_m[(2012, 1)]:.0f} % in 2012. 2012 has only {((day['weathersit'] == 3) & (year == 2012)).sum()} rain/snow-labelled days (median {_median[(2012, 3)]:,.0f} against {_median[(2012, 1)]:,.0f}), so its box is uncertain. Code 4 (heavy rain) appears only in a few hours of hour.csv.
    """)
    return


@app.cell
def _(day, hour, year):
    # Daily working copy for charts 5 and 6 and the checks; day.csv and hour.csv stay unchanged.
    days = day.copy()
    days["year"] = year
    days["temp_c"] = -8 + 47 * days["temp"]
    days["hum_pct"] = 100 * days["hum"]
    days["wind"] = 67 * days["windspeed"]
    # hours with rain or snow (codes 3 and 4 in hour.csv) and recorded hours per day
    days["rain_hours"] = days["dteday"].map((hour["weathersit"] >= 3).groupby(hour["dteday"]).sum())
    days["recorded_hours"] = days["dteday"].map(hour.groupby("dteday").size())
    # rentals against the average day of the same year (100 = average day)
    days["level"] = 100 * days["cnt"] / days.groupby("year")["cnt"].transform("mean")
    # Reference: mean of the same weekday one week before and one week after, in the same year.
    # day.csv has every calendar date in order, so 7 rows are 7 days.
    for _column in ["cnt", "temp_c", "hum_pct", "wind", "rain_hours", "recorded_hours"]:
        _same_year = days.groupby("year")[_column]
        days["ref_" + _column] = (_same_year.shift(7) + _same_year.shift(-7)) / 2
    days["vs_weeks"] = 100 * (days["cnt"] / days["ref_cnt"] - 1)   # % above (+) or below (-) the reference
    # dry comparison: no rainy hour on the day itself and on both reference days
    days["dry_comparison"] = (days["rain_hours"] == 0) & (days["ref_rain_hours"] == 0)
    return (days,)


@app.cell
def _(days, mo, pd, plt):
    # mean rentals (100 = average day of the year) per temperature band and amount of rain
    _bands = ["below 5", "5–10", "10–15", "15–20", "20–25", "25–30", "30+"]
    _colors = {"no rainy hour": "#768493", "1–5 rainy hours": "#6baed6", "6+ rainy hours": "#08519c"}
    _groups = days.assign(
        band=pd.cut(days["temp_c"], [-10, 5, 10, 15, 20, 25, 30, 40], right=False, labels=_bands),
        rain=pd.cut(days["rain_hours"], [-1, 0, 5, 24], labels=list(_colors)),
    )
    rain_band_days = _groups.pivot_table(index="band", columns="rain", values="level", aggfunc="size", observed=False)
    # groups with fewer than 5 days are left out
    rain_bands = _groups.pivot_table(index="band", columns="rain", values="level", aggfunc="mean", observed=False).where(rain_band_days >= 5)

    # the same table for each year: does the order dry > 1–5 > 6+ hold in every band?
    _year_days = _groups.pivot_table(index=["year", "band"], columns="rain", values="level", aggfunc="size", observed=False)
    _by_year = _groups.pivot_table(index=["year", "band"], columns="rain", values="level", aggfunc="mean", observed=False).where(_year_days >= 5)
    _complete = _by_year.notna().all(axis=1)
    _order = (_by_year["no rainy hour"] > _by_year["1–5 rainy hours"]) & (_by_year["1–5 rainy hours"] > _by_year["6+ rainy hours"])
    _mild_wet = _groups[(_groups["rain_hours"] >= 6) & _groups["temp_c"].between(15, 25, inclusive="left")]
    _cool_dry = _groups[(_groups["rain_hours"] == 0) & _groups["temp_c"].between(5, 10, inclusive="left")]
    order_check = pd.DataFrame({
        "bands with all three groups": _complete.groupby(level="year").sum(),
        "bands where dry > 1–5 > 6+": (_complete & _order).groupby(level="year").sum(),
        "6+ rainy hours at 15–25 °C": _mild_wet.groupby("year")["level"].mean().round(),
        "no rainy hour at 5–10 °C": _cool_dry.groupby("year")["level"].mean().round(),
    })

    _fig, _ax = plt.subplots(figsize=(18, 9))
    _x = list(range(len(_bands)))
    for _name, _color in _colors.items():
        _ax.plot(_x, rain_bands[_name], color=_color, linewidth=3, label=_name, zorder=2)
        _ax.scatter(_x, rain_bands[_name], s=6 * rain_band_days[_name], color=_color,
                    edgecolor="white", linewidth=1.5, zorder=3)
    # one key comparison: long rain on a mild day against a dry cool day
    _dry_cool = rain_bands.loc["5–10", "no rainy hour"]
    _wet_mild = rain_bands.loc[["15–20", "20–25"], "6+ rainy hours"]
    _ax.plot([1, 4], [_dry_cool, _dry_cool], color="#1f2937", linestyle=":", linewidth=2, zorder=1)
    _ax.annotate(f"6+ rainy hours on a mild day (15–25 °C)\n≈ a dry day at 5–10 °C ({_wet_mild.min():.0f}–{_wet_mild.max():.0f} vs {_dry_cool:.0f})",
                 xy=(3.5, _wet_mild.mean()), xytext=(3.5, 22), ha="center", fontsize=18,
                 arrowprops={"arrowstyle": "->", "color": "#1f2937"},
                 bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#64748b"})
    _ax.text(0.99, 0.02, "Groups with fewer than 5 days are not shown", transform=_ax.transAxes,
             ha="right", va="bottom", fontsize=14, color="#6b7280")
    _ax.set_xticks(_x, _bands)
    _ax.set_ylim(0, 175)
    _ax.set(title="At every temperature, rainier days are quieter", xlabel="Daily mean temperature (°C)",
            ylabel="Rentals (100 = average day of the year)")
    _ax.legend(loc="upper left", title="Rainy hours in the day (dot size = number of days)", title_fontsize=18, fontsize=18)
    _fig.tight_layout()
    plt.close(_fig)
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 2))", "margin": "0 auto"}),
        mo.md("At the same temperature, days with more rainy hours have fewer rentals; dry days peak at 20–25 °C."),
    ])
    return order_check, rain_bands


@app.cell(hide_code=True)
def _(checks, mo, order_check, rain_bands, temp_split):
    _rho = checks["Spearman rho"]
    _split = temp_split["Spearman rho"]
    _wet = rain_bands.loc[["15–20", "20–25"], "6+ rainy hours"]
    _gap = 100 * (1 - rain_bands["6+ rainy hours"] / rain_bands["no rainy hour"])
    mo.md(f"""
    #### **Interpretation and script · slide 5: temperature and rain together** (≈ 55 s)

    > "Now temperature and rain together. From hour.csv we count each day's rainy hours; 100 means the average day of that year, so both years are comparable. **[The three lines]** At every temperature the order is the same: dry days on top, one to five rainy hours in the middle, six or more at the bottom, in each year separately. **[Dotted line]** A mild 15 to 25 °C day with six or more rainy hours is only as busy as a dry 5 to 10 °C day: {_wet.min():.0f} to {_wet.max():.0f} against {rain_bands.loc['5–10', 'no rainy hour']:.0f}. **[Grey line]** On dry days rentals rise with temperature below 20 °C, ρ {_split[('below 20 °C', 2011)]:.2f} and {_split[('below 20 °C', 2012)]:.2f}, and fall above it, ρ {_split[('20 °C and warmer', 2011)]:.2f} and {_split[('20 °C and warmer', 2012)]:.2f}. This bend also appears within the same few weeks, so it is not just summer against winter."

    **If asked:** six or more rainy hours go with {_gap.min():.0f}–{_gap.max():.0f} % fewer rentals than dry days in the same temperature band. The order holds in {order_check['bands where dry > 1–5 > 6+'].min()} of {order_check['bands with all three groups'].min()} comparable bands in each year; long rain on a mild day against a dry 5–10 °C day: {order_check.loc[2011, '6+ rainy hours at 15–25 °C']:.0f} vs {order_check.loc[2011, 'no rainy hour at 5–10 °C']:.0f} (2011), {order_check.loc[2012, '6+ rainy hours at 15–25 °C']:.0f} vs {order_check.loc[2012, 'no rainy hour at 5–10 °C']:.0f} (2012). Within the same weeks (same weekday ±1 week, dry comparison), extra warmth goes with more rentals in cool weeks (ρ {_rho[('temperature, cool weeks (dry comparison)', 2011)]:+.2f} / {_rho[('temperature, cool weeks (dry comparison)', 2012)]:+.2f}) and with fewer in warm weeks (ρ {_rho[('temperature, warm weeks (dry comparison)', 2011)]:+.2f} / {_rho[('temperature, warm weeks (dry comparison)', 2012)]:+.2f}). The 6+ line stops at 20–25 °C because hotter days rarely had long rain. Days in one group can still differ in other ways (humidity, holidays), so these are associations.
    """)
    return


@app.cell
def _(days, mo, pd, plt):
    _days = days[days["vs_weeks"].notna()]          # first and last week of each year have no reference
    _long_rain = _days["rain_hours"] >= 6
    drops = _days.nsmallest(20, "vs_weeks")
    rises = _days.nlargest(20, "vs_weeks")
    # same count when the day and both reference days are fully recorded (24 hours each)
    _full = _days[(_days["recorded_hours"] == 24) & (_days["ref_recorded_hours"] == 24)]
    drop_check = pd.DataFrame({
        "days compared": [len(_days), len(_full)],
        "with 6+ rainy hours (%)": [100 * _long_rain.mean(), 100 * (_full["rain_hours"] >= 6).mean()],
        "20 largest drops with 6+ rainy hours": [(drops["rain_hours"] >= 6).sum(), (_full.nsmallest(20, "vs_weeks")["rain_hours"] >= 6).sum()],
        "20 largest rises with 6+ rainy hours": [(rises["rain_hours"] >= 6).sum(), (_full.nlargest(20, "vs_weeks")["rain_hours"] >= 6).sum()],
    }, index=["all days", "fully recorded days only"])

    _fig, _ax = plt.subplots(figsize=(18, 9))
    _ax.scatter(_days.loc[~_long_rain, "dteday"], _days.loc[~_long_rain, "vs_weeks"], s=16, color="#9aa5b1",
                alpha=0.5, linewidths=0, label="Other days")
    _ax.scatter(_days.loc[_long_rain, "dteday"], _days.loc[_long_rain, "vs_weeks"], s=36, color="#08519c",
                alpha=0.9, linewidths=0, label="6+ rainy hours")
    _ax.scatter(drops["dteday"], drops["vs_weeks"], s=170, facecolors="none", edgecolors="#d95f02",
                linewidths=2.2, label="20 largest drops")
    _ax.axhline(0, color="black", linewidth=1)
    # the lowest point is a recording gap, not rain
    _low = drops.iloc[0]
    _ax.annotate(f"{_low['dteday']:%d %b %Y}: {_low['recorded_hours']:.0f} of 24 hours recorded",
                 xy=(_low["dteday"], _low["vs_weeks"]), xytext=(_low["dteday"] - pd.Timedelta(days=75), _low["vs_weeks"]),
                 ha="right", va="center", fontsize=16, color="#444444",
                 arrowprops={"arrowstyle": "->", "color": "#666666"})
    _ax.text(0.99, 0.97, f"All {len(_days)} days: {100 * _long_rain.mean():.0f}% had 6+ rainy hours\n"
             f"20 largest rises: {(rises['rain_hours'] >= 6).sum()} of 20",
             transform=_ax.transAxes, ha="right", va="top", fontsize=18,
             bbox={"boxstyle": "round,pad=0.4", "fc": "white", "ec": "#64748b"})
    _ticks = pd.date_range("2011-01-01", "2013-01-01", freq="3MS")
    _ax.set_xticks(_ticks, [f"{_t:%b}\n{_t:%Y}" if _t.month == 1 else f"{_t:%b}" for _t in _ticks])
    _ax.set_ylim(-110, 190)
    _ax.set(title=f"{(drops['rain_hours'] >= 6).sum()} of the 20 largest drops were days with 6+ rainy hours",
            ylabel="Rentals vs same weekday ±1 week (%)")
    _ax.legend(loc="upper left", ncol=3, markerscale=1.2)
    _fig.tight_layout()
    plt.close(_fig)
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 2))", "margin": "0 auto"}),
        mo.md("Reference: the same weekday one week before and after (same year). Other large drops: recording gaps or holidays."),
    ])
    return drop_check, drops, rises


@app.cell(hide_code=True)
def _(checks, drop_check, drops, mo, rises):
    _r = checks["Pearson r"]
    _other = drops[drops["rain_hours"] < 6]
    _gaps = _other[_other["recorded_hours"] < 20]
    _low = _gaps.loc[_gaps["vs_weeks"].idxmin()]
    _calendar = _other[_other["recorded_hours"] >= 20]
    mo.md(f"""
    #### **Interpretation and script · slide 6: unusual days** (≈ 50 s)

    > "Now unusual days. We compare every day with the same weekday one week before and after, in the same year, which removes season, weekday pattern and growth; zero means as usual. **[Blue dots]** Days with six or more rainy hours mostly sit below zero: more rain than on the comparison days goes with a bigger drop, r {_r[('rainy hours (all days)', 2011)]:.2f} and {_r[('rainy hours (all days)', 2012)]:.2f}. **[Orange rings]** Of the 20 largest drops, {(drops['rain_hours'] >= 6).sum()} had six or more rainy hours, against {drop_check.loc['all days', 'with 6+ rainy hours (%)']:.0f} % of all days, and none of the 20 largest rises did. The other {len(_other)}: {len(_gaps)} recording gaps, like {_low['dteday']:%d %B %Y} with {_low['recorded_hours']:.0f} recorded hour, plus Christmas Eve 2011 and the Saturday after Thanksgiving 2012. These quiet days link to Q3."

    **If asked:** with fully recorded days only, the result is the same: {drop_check.loc['fully recorded days only', '20 largest drops with 6+ rainy hours']} of 20 drops and {drop_check.loc['fully recorded days only', '20 largest rises with 6+ rainy hours']} of 20 rises had six or more rainy hours. {(rises['ref_rain_hours'] > 0).sum()} of the 20 largest rises had rain on their comparison days, so the reference itself was low. Drops with fewer than six rainy hours: {', '.join(f"{_d:%a %d %b %Y} ({_h:.0f} h recorded)" for _d, _h in zip(_other['dteday'], _other['recorded_hours']))}.
    """)
    return


@app.cell(hide_code=True)
def _(checks, day, drops, mo, rain_bands, raw_weather_stats):
    _s = raw_weather_stats
    _r = checks["Pearson r"]
    _gap = 100 * (1 - rain_bands["6+ rainy hours"] / rain_bands["no rainy hour"])
    mo.md(f"""
    ## **Answer: how is bike-sharing activity associated with weather?**

    | Weather | What we see (2011 / 2012) |
    |:---|:---|
    | **Temperature** | Strongest signal: r {_s.loc[('temp', 2011), 'Pearson r']:.2f} / {_s.loc[('temp', 2012), 'Pearson r']:.2f}, ρ {_s.loc[('temp', 2011), 'Spearman rho']:.2f} / {_s.loc[('temp', 2012), 'Spearman rho']:.2f}. Rentals rise up to 20–25 °C and fall on the hottest dry days. Felt temperature repeats it (r = {day['temp'].corr(day['atemp']):.2f}). |
    | **Rain** (hours from hour.csv) | Clearest drop: 6+ rainy hours go with {_gap.min():.0f}–{_gap.max():.0f} % fewer rentals than dry days at the same temperature; against nearby weeks r {_r[('rainy hours (all days)', 2011)]:.2f} / {_r[('rainy hours (all days)', 2012)]:.2f}; {(drops['rain_hours'] >= 6).sum()} of the 20 largest drops. |
    | **Humidity** | No association on its own (r {_s.loc[('hum', 2011), 'Pearson r']:.2f} / {_s.loc[('hum', 2012), 'Pearson r']:.2f}); its link appears mainly together with rain. |
    | **Wind** | Weak (r {_s.loc[('windspeed', 2011), 'Pearson r']:.2f} / {_s.loc[('windspeed', 2012), 'Pearson r']:.2f}): a secondary signal. |
    | **Weather label** | Rain/snow days are much quieter, but the label misses most rainy hours; without rain, misty days are about as busy as clear days. |

    These are associations, not proven causes: the data have no rainfall amount, bike availability or trip purpose.

    **Team links:** Q1: does the July dip match the hottest days? · Q2: casual rentals fall more on rainy days than registered ones · Q3: most large local drops had 6+ rainy hours.
    """)
    return


@app.cell(hide_code=True)
def _(drops, mo):
    mo.md(f"""
    #### **Interpretation and script · slide 7: answer** (≈ 40 s)

    > "So, our answer. Temperature is the strongest signal, but it bends: the busiest dry days are at 20 to 25 °C. Rain is the clearest drop: at every temperature rainier days are quieter, and {(drops['rain_hours'] >= 6).sum()} of the 20 largest drops had six or more rainy hours. Humidity, wind and the mist label add little once rain and season are considered. All of this is association, not proof: the data have no rainfall amount, bike availability or trip purpose. Next steps with the team: the July dip with Q1, casual riders and rain with Q2, and rainy hours for Q3's quiet days."
    """)
    return


@app.cell
def _(days, drop_check, mo, order_check, pd):
    # Pearson r and Spearman rho (Pearson r of the ranks) for every check used in the scripts.
    # 1. each day against the same weekday one week before and after (ref_... columns of days)
    _compared = days["vs_weeks"].notna()
    _dry = days["dry_comparison"]
    _cool = days["ref_temp_c"] < 20
    _tests = {
        "rainy hours (all days)": ("rain_hours", _compared),
        "temperature, cool weeks (dry comparison)": ("temp_c", _dry & _cool),
        "temperature, warm weeks (dry comparison)": ("temp_c", _dry & ~_cool),
        "humidity (all days)": ("hum_pct", _compared),
        "humidity (dry comparison)": ("hum_pct", _dry),
        "wind (all days)": ("wind", _compared),
        "wind (dry comparison)": ("wind", _dry),
    }
    _rows = []
    for _name, (_column, _keep) in _tests.items():
        for _year in [2011, 2012]:
            _part = days[_keep & (days["year"] == _year)]
            _difference = _part[_column] - _part["ref_" + _column]
            _rows.append({"check": _name, "year": _year, "days": len(_part),
                          "Pearson r": _difference.corr(_part["vs_weeks"]),
                          "Spearman rho": _difference.rank().corr(_part["vs_weeks"].rank())})
    checks = pd.DataFrame(_rows).set_index(["check", "year"])

    # 2. temperature and rentals on days without any rainy hour, below and above 20 °C
    _no_rain = days[days["rain_hours"] == 0]
    _rows = []
    for _name, _keep in {"below 20 °C": _no_rain["temp_c"] < 20, "20 °C and warmer": _no_rain["temp_c"] >= 20}.items():
        for _year in [2011, 2012]:
            _part = _no_rain[_keep & (_no_rain["year"] == _year)]
            _rows.append({"days without rainy hours": _name, "year": _year, "days": len(_part),
                          "Pearson r": _part["temp_c"].corr(_part["level"]),
                          "Spearman rho": _part["temp_c"].rank().corr(_part["level"].rank())})
    temp_split = pd.DataFrame(_rows).set_index(["days without rainy hours", "year"])

    # 3. misty against clear days, both without any rainy hour
    mist_check = (_no_rain[_no_rain["weathersit"] <= 2].groupby(["year", "weathersit"])["level"]
                  .agg(["size", "mean"]).rename(columns={"size": "days", "mean": "mean level"}))

    mo.vstack([
        mo.md("""
        ### Numbers behind the scripts

        **Reference:** each day is compared with the mean of the same weekday one week before and one week after, within the same year (`ref_...` columns). x = how much warmer, more humid, windier or rainier the day was than its reference days; y = % more or fewer rentals than the reference days. This removes slow seasonal change, the weekday pattern and the growth between the years, but not the other weather on the same day. **Dry comparison:** no rainy hour on the day and on both reference days. **Level:** 100 = average day of that year. All coefficients are descriptive; neighbouring days are not independent, so no p-values are given.
        """),
        mo.md("**1. Same weekday one week before and after**"), mo.Html(checks.round(2).to_html()),
        mo.md("**2. Temperature on days without rainy hours**"), mo.Html(temp_split.round(2).to_html()),
        mo.md("**3. Misty against clear days, both without rainy hours**"), mo.Html(mist_check.round(1).to_html()),
        mo.md("**4. Chart 5, separately for each year**"), mo.Html(order_check.to_html()),
        mo.md("**5. Chart 6: 6+ rainy hours among the largest drops and rises**"), mo.Html(drop_check.round(1).to_html()),
    ])
    return checks, mist_check, temp_split


@app.cell(hide_code=True)
def _(day, days, drops, mo, pd, year):
    # Q1: June against July
    _month = day.groupby([year, "mnth"])["cnt"].mean()
    _temp = days.groupby(["year", "mnth"])["temp_c"].mean()
    # Q2: casual and registered rentals within the same year and day type
    _rows = []
    for (_year, _working), _part in days.groupby(["year", "workingday"]):
        for _user in ["casual", "registered"]:
            _warm = _part.loc[_part["temp_c"].between(20, 25, inclusive="left"), _user].mean()
            _cold = _part.loc[_part["temp_c"] < 5, _user].mean()
            _wet = _part.loc[_part["rain_hours"] >= 6, _user].mean()
            _dry = _part.loc[_part["rain_hours"] == 0, _user].mean()
            _rows.append({"user": _user, "times": _warm / _cold, "rain": 100 * (1 - _wet / _dry)})
    _users = pd.DataFrame(_rows).groupby("user").agg(["min", "max"])
    # Q3: 1.5 x IQR below the box within month, season and weekday, both years pooled
    _flagged = set()
    for _group in ["mnth", "season", "weekday"]:
        for _, _part in day.groupby(_group):
            _q1, _q3 = _part["cnt"].quantile([0.25, 0.75])
            _flagged |= set(_part.loc[_part["cnt"] < _q1 - 1.5 * (_q3 - _q1), "dteday"])
    _base = "https://github.com/fkropfhamer/bike_sharing/blob/6a4fed27d2fe87b795fc6d9549ed06ed62857670/"
    mo.md(f"""
    ## **Links to Q1–Q3** (for the team, not on the slides)

    The links point to the teammates' notebooks at commit 6a4fed2. Nothing has been sent yet.

    **Q1: time patterns** (direction: Q4 → Q1, a weather view of the monthly pattern)

    - Found: July is below June in both years ({_month[(2011, 7)] / _month[(2011, 6)] - 1:+.0%} and {_month[(2012, 7)] / _month[(2012, 6)] - 1:+.0%}) although it is warmer ({_temp[(2011, 7)]:.1f} against {_temp[(2011, 6)]:.1f} °C in 2011, {_temp[(2012, 7)]:.1f} against {_temp[(2012, 6)]:.1f} °C in 2012), and Q4 sees fewer rentals on the hottest dry days.
    - Ask: is the July dip concentrated on the hottest days? Q1's [monthly comment]({_base}question_1.py#L185) already links May–October to weather. Could the [hourly profile]({_base}question_1.py#L48), which uses all days, be split into working and free days?

    **Q2: casual vs registered** (direction: both ways, user groups × weather)

    - Found (same year and day type): 20–25 °C against below 5 °C is ×{_users.loc['casual', ('times', 'min')]:.1f}–{_users.loc['casual', ('times', 'max')]:.1f} for casual and ×{_users.loc['registered', ('times', 'min')]:.1f}–{_users.loc['registered', ('times', 'max')]:.1f} for registered rentals; with 6+ rainy hours casual rentals are {_users.loc['casual', ('rain', 'min')]:.0f}–{_users.loc['casual', ('rain', 'max')]:.0f} % and registered {_users.loc['registered', ('rain', 'min')]:.0f}–{_users.loc['registered', ('rain', 'max')]:.0f} % below dry days.
    - Ask: does [Q2's hourly weather chart]({_base}question_2.py#L54-L58) show the same when years and day types are separated?

    **Q3: variability and unusual days** (direction: Q4 → Q3, rain and recording gaps as candidate explanations)

    - Found: {(drops['rain_hours'] >= 6).sum()} of the 20 largest drops against the same weekday ±1 week had long rain. Recomputing Q3's rule ([pooled boxplots]({_base}Q3_daily_variability.py#L319), [1.5 × IQR]({_base}Q3_daily_variability.py#L384) within month, season or weekday) flags only {', '.join(f"{_d:%d %b %Y}" for _d in sorted(_flagged))} as unusually low.
    - Ask: could Q3 add the same-weekday comparison or a rainy-hours column to its unusual days, and mark days with missing hours?
    """)
    return


if __name__ == "__main__":
    app.run()
