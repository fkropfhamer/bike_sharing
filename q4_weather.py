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

    # Highlight the same two Fridays in every chart. The label offsets only move the text.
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

    return day, hour, mark_fridays, year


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
def _(YEAR_COLORS, day, mark_fridays, mo, plt, raw_weather_stats, year):
    _temps = {"temp": ("Measured temperature", -8 + 47 * day["temp"]),
              "atemp": ("Felt temperature", -16 + 66 * day["atemp"])}
    _fig, _axes = plt.subplots(1, 2, figsize=(18, 9), sharex=True, sharey=True)
    for _ax, (_variable, (_name, _values)) in zip(_axes, _temps.items()):
        for _y, _color in YEAR_COLORS.items():
            _ax.scatter(_values[year == _y], day.loc[year == _y, "cnt"], s=30,
                        color=_color, alpha=0.6, linewidths=0, label=str(_y))
        # Label the two days once on the left. Keep their symbols on the felt-temperature plot.
        _offsets = [(25, -69), (-67, 19)] if _variable == "temp" else None
        mark_fridays(_ax, _values, _offsets, fmt=" · {x:.1f}°C\n{:,.0f} rentals")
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
        mo.md(f"Measured and felt temperature show similar rental patterns. Their correlation is r = {day['temp'].corr(day['atemp']):.2f}."),
    ])
    return


@app.cell(hide_code=True)
def _(day, mo, raw_weather_stats, year):
    _t = raw_weather_stats.loc["temp"]
    _mean = day.groupby(year)["cnt"].mean()

    # Slide 1 Q&A. Subtract the mean of each day's own year from both variables.
    _temp_c = 47 * day["temp"] - 8
    _temp_mean = _temp_c.groupby(year).mean()
    _temp_diff = _temp_c - _temp_c.groupby(year).transform("mean")
    _rental_diff = day["cnt"] - day["cnt"].groupby(year).transform("mean")

    # One Pearson correlation across all days, before and after centering.
    _overall_r = _temp_c.corr(day["cnt"])
    _centered_r = _temp_diff.corr(_rental_diff)

    # Two real days near 22°C for the example below.
    _aug = day.index[day["dteday"] == "2011-08-30"][0]
    _jun = day.index[day["dteday"] == "2012-06-15"][0]

    # inside summer alone (season 3): does a warmer day still mean a busier day?
    _summer = {_y: _p.loc[_p["season"] == 3, "temp"].corr(_p.loc[_p["season"] == 3, "cnt"]) for _y, _p in day.groupby(year)}
    mo.md(f"""
    #### **Interpretation and script · slide 1** (≈ 70 s)

    *[Nhìn sang Sajid. 0,63 thuộc Q3. Khi tách năm, chỉ hai giá trị r ở góc dưới hình trái.]*

    Thank you, Sajid. Warmer days tended to be busier. Across both years, Pearson’s r was **zero point six three**.

    Each dot represents one day. Within each year, the correlation is higher. **Zero point seven seven** in blue for twenty eleven, **zero point seven one** in orange for twenty twelve. Spearman gives similar results.

    *[Ở cùng mức nhiệt độ, chỉ từ các điểm xanh lên các điểm cam.]*

    Why? Twenty twelve was **less than a degree warmer** on average, but daily rentals rose **sixty-four percent**. At similar temperatures, orange dots often sit higher. That extra spread weakens the overall correlation.

    *[Về hình trái. Gần 22°C, chỉ ô vuông tím 1/6 trước, rồi tam giác xanh ngọc 15/6.]*

    Felt temperature looks similar. Now look near **twenty-two degrees**.

    I found two Fridays there, both in June twenty twelve. One had about **four thousand rentals**, the other nearly **eight thousand**. What else was different?


    **If asked** · Spearman’s ρ was {_t.loc[2011, 'Spearman rho']:.2f} in 2011 and {_t.loc[2012, 'Spearman rho']:.2f} in 2012. Daily rentals grew by {_mean[2012] / _mean[2011] - 1:.0%}. Within summer alone, Pearson’s r was {_summer[2011]:.2f} and {_summer[2012]:.2f}. The flagged felt-temperature reading on 17 August 2012 stays in the data.

    #### Slide 1 · Q&A only

    **Why did you subtract each year’s averages?**

    I wanted to know whether **warmer-than-usual days were also busier than usual**. Average daily rentals rose from {_mean[2011]:,.0f} in 2011 to {_mean[2012]:,.0f} in 2012, while average temperature rose by only {_temp_mean[2012] - _temp_mean[2011]:.2f}°C. I used each year’s own averages so that this gap in rental levels wouldn’t blur the pattern.

    **How did you get {_centered_r:.2f}?**

    For each day, I subtracted that year’s average temperature from the day’s temperature. I did the same for rentals. Then I calculated Pearson’s r once across all {len(day)} pairs of differences. It went from **{_overall_r:.2f} to {_centered_r:.2f}**. I kept every day in the calculation.

    **Can you give an example from the graph?**

    Remember the question about 22 degrees? On 30 August 2011 and 15 June 2012, the recorded daily temperature was {_temp_c.loc[_aug]:.2f}°C on both days. We had {day.loc[_aug, 'cnt']:,} rentals on the first day and {day.loc[_jun, 'cnt']:,} on the second. Both days were warmer and busier than their own year’s average.

    - **30 August 2011** was {_temp_diff.loc[_aug]:.2f}°C warmer, with {_rental_diff.loc[_aug]:,.0f} more rentals than the 2011 average.
    - **15 June 2012** was {_temp_diff.loc[_jun]:.2f}°C warmer, with {_rental_diff.loc[_jun]:,.0f} more rentals than the 2012 average.

    **Did you average the two yearly correlations?**

    No. I used all the individual days. Imagine sliding each cloud of dots until its centre is at zero on both axes. Each cloud keeps its shape and its own correlation. The gap between their centres disappears, so the combined correlation can change. In our data it got stronger.

    **How does this compare with Spearman on slide 1?**

    The {_centered_r:.2f} is Pearson’s r for the deviations from the yearly averages. For Spearman, I ranked temperatures and rental counts separately within each year. The values on the graph are {_t.loc[2011, 'Spearman rho']:.2f} in 2011 and {_t.loc[2012, 'Spearman rho']:.2f} in 2012. Warmer days generally ranked higher in rentals in both years.

    **Does this show that warmer weather caused more rentals?**

    No. We only removed the differences in the yearly averages. Seasons, rain and the day of the week can still matter.
    """)
    return


@app.cell
def _(YEAR_COLORS, day, mark_fridays, mo, plt, raw_weather_stats, year):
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
    #### **Interpretation and script · slide 2** (≈ 18 s)

    *[So ô vuông tím 76% với tam giác 59%. Sau đó chỉ từ dưới lên trong dải xám.]*

    The quieter Friday was more humid. Were humid days generally quieter?

    Look up through the grey band. Similar humidity, very different rental counts. Both years show almost no correlation.


    **If asked:** the grey band is {_q1:.0f}–{_q3:.0f} % humidity. The zero reading on 10 Mar 2011 is kept and flagged. "Dry" means no rainy hour on the day and on both comparison days (tables at the end of the notebook). Humidity and wet hours had r = {_with_rain[2011]:.2f} and {_with_rain[2012]:.2f}. For dry comparisons, the change in humidity and the percentage change in rentals had r = {_r[('humidity (dry comparison)', 2011)]:+.2f} and {_r[('humidity (dry comparison)', 2012)]:+.2f}. The raw Pearson correlations were {_h.loc[2011, 'Pearson r']:.2f} and {_h.loc[2012, 'Pearson r']:.2f}.
    """)
    return


@app.cell
def _(YEAR_COLORS, day, mark_fridays, mo, plt, raw_weather_stats, year):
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
    #### **Interpretation and script · slide 3** (≈ 21 s)

    *[Chỉ tam giác 11,8 rồi ô vuông 15,9. Lướt qua toàn bộ các điểm và chỉ hai hệ số r.]*

    The quieter Friday was also windier. Across all days, the downward trend is weak. Pearson’s r is **minus zero point two eight** in both years.

    But **did it rain that Friday?**


    **If asked:** mean wind is about {_by_month.loc[[2, 3, 4]].mean():.0f} in February–April and {_by_month.loc[[7, 8, 9]].mean():.0f} in July–September. The wind unit is not documented in the dataset, so only the direction and strength of the association are interpreted. Spearman’s ρ was {_w.loc[2011, 'Spearman rho']:.2f} and {_w.loc[2012, 'Spearman rho']:.2f}. For dry comparisons, Pearson’s r was {_r[('wind (dry comparison)', 2011)]:+.2f} and {_r[('wind (dry comparison)', 2012)]:+.2f}.
    """)
    return


@app.cell
def _(day, days, hour, mark_fridays, mo, plt, year):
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
    plt.close(_fig)
    _wet_days = int(((hour["weathersit"] >= 3).groupby(hour["dteday"]).sum() > 0).sum())
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 180px) * 4 / 3))", "margin": "0 auto"}),
        mo.md(f"Only {(day['weathersit'] == 3).sum()} days carry the rain/snow label, but hour.csv records rain or snow on {_wet_days} days, mostly inside 'clear' or 'misty' days."),
    ])
    return


@app.cell(hide_code=True)
def _(day, days, hour, mist_check, mo, year):
    _apr22 = days.loc[days["dteday"] == "2012-04-22"].iloc[0]   # quiet day marked in Q3
    _heavy = hour[hour["weathersit"] == 4]                      # the only hours with code 4
    _rho = {_y: _part["weathersit"].rank().corr(_part["cnt"].rank()) for _y, _part in day.groupby(year)}
    _median = day.groupby([year, "weathersit"])["cnt"].median()
    _misty = days[days["weathersit"] == 2]
    _m = mist_check["mean level"]
    mo.md(f"""
    #### **Interpretation and script · slide 4** (≈ 49 s)

    *[Chỉ ô vuông tím 1/6 trong hộp cam ở giữa. So nét đen ở hai hộp cam còn lại.]*

    The daily label says **mist or cloud**. That’s the middle orange box.

    Compare the other two orange boxes for twenty twelve. Median rentals went from about **six thousand four hundred** on clear days to **sixteen hundred** on days labelled rain or snow.

    *[Chỉ dòng dưới hình. Khi nhắc hai thứ Sáu, chỉ tam giác 0 giờ rồi ô vuông 11 giờ.]*

    Only **twenty-one days** across both years had that label. But when I checked hour by hour, **three hundred days** had some rain or snow.

    Our busier Friday had **no wet hours**. The one labelled misty had **eleven**.

    So I grouped days by wet hours.


    **If asked:** on days without rainy hours, misty and clear days reach {_m[(2011, 2)]:.0f} and {_m[(2011, 1)]:.0f} % of the year's average day in 2011, {_m[(2012, 2)]:.0f} and {_m[(2012, 1)]:.0f} % in 2012. 2012 has only {((day['weathersit'] == 3) & (year == 2012)).sum()} rain/snow-labelled days (median {_median[(2012, 3)]:,.0f} against {_median[(2012, 1)]:,.0f}), so its box is uncertain. Code 4 (heavy rain/snow) never labels a whole day: it appears in only {len(_heavy)} single hours of hour.csv ({', '.join(f'{_d:%d %b %Y} {_h:02d}:00' for _d, _h in zip(_heavy['dteday'], _heavy['hr']))}), and those days carry the daily labels {', '.join(str(day.loc[day['dteday'] == _d, 'weathersit'].iloc[0]) for _d in _heavy['dteday'])}. The daily label and rentals had Spearman’s ρ of {_rho[2011]:.2f} and {_rho[2012]:.2f}. Of {len(_misty)} misty days, {(_misty['rain_hours'] > 0).sum()} included rain or snow. On 22 April the hourly records show {_apr22['rain_hours']} wet hours.
    """)
    return


@app.cell
def _(day, hour, year):
    # Daily working copy for chart 5, the checks and the link to Q3; day.csv and hour.csv stay unchanged.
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
    # the 20 days furthest below their reference (link to Q3's unusual days)
    largest_drops = days.nsmallest(20, "vs_weeks")
    return days, largest_drops


@app.cell
def _(YEAR_COLORS, days, hour, mark_fridays, mo, pd, plt):
    # The tail is sparse: in 2012 just one day had exactly 17 wet hours.
    _labels = ["0 (dry)", "1–2", "3–5", "6–9", "10+"]
    _bands = pd.cut(days["rain_hours"], [-1, 0, 2, 5, 9, 24], labels=_labels)
    _groups = days.groupby([_bands, "year"], observed=True)["cnt"]
    rain_means = _groups.mean().unstack("year")
    rain_counts = _groups.size().unstack("year")
    # For each day, find the dry-day mean for its year and 5°C band, e.g. [20, 25).
    _temp_band = (days["temp_c"] // 5) * 5
    _dry = days["cnt"].where(days["rain_hours"] == 0)
    _benchmark = _dry.groupby([days["year"], _temp_band]).transform("mean")
    assert _benchmark.notna().all(), "A temperature band has no dry days in that year."
    # Each day contributes one benchmark, so the temperature mix matches the group.
    matched_dry = _benchmark.groupby([_bands, days["year"]], observed=True).mean().unstack("year")
    matched_gap = 1 - rain_means / matched_dry
    april_day = days.loc[days["dteday"] == "2012-04-22"].iloc[0]
    _april_x = _bands.cat.codes.loc[april_day.name]

    # Split all three Sundays at the first wet record on 22 April.
    _date = april_day["dteday"]
    _week = pd.Timedelta(days=7)
    _sundays = hour[hour["dteday"].isin([_date - _week, _date, _date + _week])]
    _wet = _sundays.loc[(_sundays["dteday"] == _date) & (_sundays["weathersit"] >= 3), "hr"]
    _start = _wet.min()
    assert len(_sundays) == 72 and _sundays.groupby("dteday")["hr"].nunique().min() == 24
    assert sorted(_wet) == list(range(_start, 24))
    april_before = _sundays[_sundays["hr"] < _start].groupby("dteday")["cnt"].sum()
    april_after = _sundays[_sundays["hr"] >= _start].groupby("dteday")["cnt"].sum()
    # Each period has its own comparison with 15 and 29 April.
    _before_change = april_before[_date] / april_before.drop(_date).mean() - 1
    _after_change = april_after[_date] / april_after.drop(_date).mean() - 1

    _fig, _ax = plt.subplots(figsize=(18, 8.5))
    _ink = "#172c42"
    _x = range(len(_labels))
    for _year, _color in YEAR_COLORS.items():
        _values = rain_means[_year]
        _offset = 25 if _year == 2012 else -23
        _ax.plot(_x, _values, color=_color, linewidth=4, marker="o", markersize=13,
                 markeredgecolor="white", markeredgewidth=1.5, label=f"{_year} average")
        for _i, _value in enumerate(_values):
            # Keep the last blue label clear of the April diamond.
            _label_xy = (-63, -13) if _year == 2011 and _i == 4 else (0, _offset)
            _ax.annotate(f"{_value:,.0f}", (_i, _value), xytext=_label_xy,
                         textcoords="offset points", ha="center", va="center",
                         fontsize=19, weight="bold", color=_color)

    # Circles are group averages. The two Fridays and the April Sunday are individual days.
    mark_fridays(_ax, _bands.cat.codes, [(-42, 50), (36, 0)])
    # Q3's Sunday is one observation within the 2012 group at the right.
    _ax.scatter(_april_x, april_day["cnt"], s=220, marker="D", facecolor=_ink,
                edgecolor="white", linewidth=1.5, zorder=5)
    # Use the empty space below the lines for the two same-hour comparisons.
    _ax.add_patch(plt.Rectangle((0.20, 190), 3.30, 1730, facecolor="#f2f6fa", edgecolor="#adc0cc"))
    _ax.annotate("", xy=(_april_x, april_day["cnt"]), xytext=(3.50, april_day["cnt"]),
                 arrowprops={"arrowstyle": "->", "color": _ink, "lw": 2, "shrinkB": 12})
    _time = f"{_start:02d}:00"
    _ax.text(1.85, 1560, f"22 April 2012 (Q3)  ·  {april_day['cnt']:,} rentals  ·  {len(_wet)} wet hours from {_time}",
             ha="center", va="center", fontsize=20, weight="bold", color=_ink)
    _ax.vlines(1.85, 765, 1260, color="#adc0cc", linewidth=1.3)
    for _xpos, _label, _change in [(0.8, "Before", _before_change), (2.43, "From", _after_change)]:
        _ax.text(_xpos, 1010, f"{_label} {_time}", ha="center", va="center", fontsize=22, color=_ink)
        _ax.text(_xpos + 0.65, 1010, f"{_change:+.0%}".replace("-", "−"), ha="center", va="center",
                 fontsize=29, weight="bold", color="#aa3029" if _change < 0 else _ink)
    _ax.text(1.85, 505, "Compared with the average for the same hours on 15 and 29 April",
             ha="center", va="center", fontsize=18, color="#435c71")
    _ticks = [f"{_label}\n{rain_counts.loc[_label, 2011]} / {rain_counts.loc[_label, 2012]} days"
              for _label in _labels]
    _ax.set_xticks(_x, _ticks)
    _ax.set_yticks(range(0, 8001, 1000), [f"{_v:,}" for _v in range(0, 8001, 1000)])
    _ax.set_xlim(-0.24, 4.24)
    _ax.set_ylim(0, 8400)
    _ax.set(title="Days with 10+ wet hours averaged about half as many rentals as dry days",
            xlabel="Recorded hours of rain or snow per day    (day counts shown as 2011 / 2012)", ylabel="Rentals per day")
    _ax.grid(axis="x", visible=False)
    _ax.legend(loc="upper right", frameon=False)
    _fig.tight_layout()
    plt.close(_fig)
    _gap = matched_gap.loc["10+"]
    mo.vstack([
        mo.center(_fig).style({"max-width": "min(100%, calc((100vh - 190px) * 2))", "margin": "0 auto"}),
        mo.md(f"Compared with dry days in the same 5°C band, days with 10+ wet hours averaged **{_gap[2011]:.0%} fewer rentals in 2011** and **{_gap[2012]:.0%} fewer in 2012**."),
    ])
    return (
        april_after,
        april_before,
        april_day,
        matched_dry,
        matched_gap,
        rain_counts,
        rain_means,
    )


@app.cell(hide_code=True)
def _(
    april_after,
    april_before,
    april_day,
    days,
    matched_dry,
    matched_gap,
    mo,
    pd,
    rain_counts,
    rain_means,
):
    _date = april_day["dteday"]
    _before_avg = april_before.drop(_date).mean()
    _after_avg = april_after.drop(_date).mean()
    _summary = pd.concat({"Mean daily rentals": rain_means.round().astype(int),
                          "Days": rain_counts,
                          "Matched dry mean": matched_dry.round().astype(int),
                          "Change vs matched dry (%)": (-100 * matched_gap).round(1) + 0.0}, axis=1)
    _warm = days[(days["year"] == 2012) & (days["temp_c"] >= 20) & (days["temp_c"] < 25)]
    _dry = _warm.loc[_warm["rain_hours"] == 0, "cnt"]
    _wet = _warm.loc[_warm["rain_hours"] >= 10, "cnt"]
    mo.vstack([mo.md(f"""
    #### **Interpretation and script · slide 5** (≈ 80 s)

    *[Theo các chấm tròn trên đường cam từ 0 đến 10+ giờ, rồi so hai đầu đường xanh.]*

    Follow the orange line from dry days to **ten or more wet hours**. Average rentals fall from six thousand to just over three thousand. That’s roughly half in both years.

    *[Chỉ dòng dưới biểu đồ. Đây là phép so sánh riêng trong cùng năm và cùng dải nhiệt độ.]*

    Could those wet days simply have been colder? Compared with dry days in the same year and five-degree range, rentals were still **forty-nine percent lower** in twenty eleven and **forty-five percent lower** in twenty twelve.

    *[Chỉ hình thoi dưới cùng ở nhóm 10+ giờ. Đây là Chủ nhật 22/4, khác với hai thứ Sáu.]*

    The diamond marks one day in that last group. Remember **April twenty-second** on Sajid’s heatmap? Just **one thousand and twenty-seven rentals** that Sunday.

    **But was it quiet the whole day?**

    *[Chỉ +16%, rồi -89%. So đúng từng khung giờ với trung bình của ngày 15/4 và 29/4.]*

    Before seven that morning, rentals were **sixteen percent higher** than the average for those hours on the two neighbouring Sundays.

    From seven onwards, **all seventeen hourly records showed rain or snow**. Compared with those same hours on the other Sundays, rentals were **eighty-nine percent lower**.


    **The same hours on three Sundays** · Before 07:00 on 22 April there were {april_before[_date]:,} rentals, compared with {_before_avg:,.0f} on average on 15 and 29 April, or {april_before[_date] / _before_avg - 1:.0%} more. From 07:00 onwards there were {april_after[_date]:,} versus {_after_avg:,.0f}, or {1 - april_after[_date] / _after_avg:.0%} fewer. All three Sundays have 24 hourly records. The 22nd was also colder than the other two Sundays.

    **How to read the chart** · Each circle is a raw group mean. The diamond is one Sunday included in the 2012 mean, with all 24 hours recorded and {1 - april_day['cnt'] / rain_means.loc['10+', 2012]:.0%} fewer rentals than that group’s average.

    **Temperature check** · For each wet day, take the mean for dry days in its year and 5°C band. Compare the group’s mean with the average of these benchmarks. Each wet day counts once. This leaves other differences, such as day of the week, uncontrolled.

    **Back to 22°C** · In 2012, from 20°C up to but excluding 25°C, {len(_dry)} dry days averaged {_dry.mean():,.0f} rentals. Only {len(_wet)} days had 10+ wet hours, averaging {_wet.mean():,.0f}. The percentages below use all temperature bands.
    """), mo.Html(_summary.to_html())])
    return


@app.cell(hide_code=True)
def _(checks, day, largest_drops, matched_gap, mo, raw_weather_stats):
    _s = raw_weather_stats
    _r = checks["Pearson r"]
    _gap = 100 * matched_gap.loc["10+"]
    mo.md(f"""
    ## **Answer: how is bike-sharing activity associated with weather?**

    | Weather | What we see (2011 / 2012) |
    |:---|:---|
    | **Temperature** | Strongest signal: r {_s.loc[('temp', 2011), 'Pearson r']:.2f} / {_s.loc[('temp', 2012), 'Pearson r']:.2f}, ρ {_s.loc[('temp', 2011), 'Spearman rho']:.2f} / {_s.loc[('temp', 2012), 'Spearman rho']:.2f}. Rentals rise up to 20–25 °C and fall on the hottest dry days. Felt temperature shows a similar pattern (r = {day['temp'].corr(day['atemp']):.2f} with measured temperature). |
    | **Rain** (hours from hour.csv) | Days with 10+ wet hours averaged {_gap.loc[2011]:.0f}% / {_gap.loc[2012]:.0f}% fewer rentals than dry days in the same year and 5 °C band. Against nearby matching weekdays, r {_r[('rainy hours (all days)', 2011)]:.2f} / {_r[('rainy hours (all days)', 2012)]:.2f}. |
    | **Humidity** | Daily humidity had little correlation with rentals in either year (r {_s.loc[('hum', 2011), 'Pearson r']:.2f} / {_s.loc[('hum', 2012), 'Pearson r']:.2f}). |
    | **Wind** | Weak (r {_s.loc[('windspeed', 2011), 'Pearson r']:.2f} / {_s.loc[('windspeed', 2012), 'Pearson r']:.2f}): a secondary signal. |
    | **Weather label** | Rain/snow days are much quieter, but the label misses most wet hours; without rain, misty days are about as busy as clear days. |

    These are associations, not proven causes: the data have no rainfall amount, bike availability or trip purpose.

    **Q1** · Does the July dip match the hottest days? **Q2** · Compared with dry days, the percentage drop on days with 6+ wet hours was larger for casual than for registered rentals. **Q3** · {(largest_drops['rain_hours'] >= 6).sum()} of the 20 sharpest local drops had 6+ wet hours.
    """)
    return


@app.cell(hide_code=True)
def _(days, largest_drops, mo):
    _eligible = days[days["vs_weeks"].notna()]
    _six = days[days["rain_hours"] >= 6]
    _dry = days[days["rain_hours"] == 0]
    _keys = ["year", "workingday"]
    _users = ["casual", "registered"]
    _gap = 1 - _six.groupby(_keys)[_users].mean() / _dry.groupby(_keys)[_users].mean()
    mo.md(f"""
    #### **Interpretation and script · slide 6** (≈ 56 s)

    *[Chỉ dòng Q3 ở cuối slide. Quay lại tổng lượt thuê cả ngày. Xếp hạng theo phần trăm giảm.]*

    Were other unusually quiet days wet too? I compared each day’s total with the average for the same weekday a week before and after.

    About **one in eight** of those days had six or more wet hours. Among the twenty biggest percentage drops, **fifteen** had at least six wet hours.

    *[Lướt qua bảng. Nhìn khán giả khi quay lại ví dụ hai ngày thứ Sáu.]*

    Temperature had the strongest correlation. Humidity and wind were much weaker. Wet days stood out among the biggest drops. We can’t tell how much was due to rain.

    So, back to our two Fridays. At **twenty-two degrees**, I’d still ask, **did it rain, and for how long?**

    Thank you.

    **Q3 check** · {(_eligible["rain_hours"] >= 6).sum()} of {len(_eligible)} eligible days and {(largest_drops["rain_hours"] >= 6).sum()} of the 20 largest percentage drops had at least six recorded wet hours.

    **Q2 check** · For each year, we compare days with at least six wet hours with dry days, separately for working and non-working days. The percentage gap ranges from {_gap["casual"].min():.0%} to {_gap["casual"].max():.0%} for casual rentals and from {_gap["registered"].min():.0%} to {_gap["registered"].max():.0%} for registered rentals.
    """)
    return


@app.cell
def _():
    return


@app.cell
def _(days, mo, pd):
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

        **Reference:** each day is compared with the mean of the same weekday one week before and one week after, within the same year (`ref_...` columns). x = how much warmer, more humid, windier or rainier the day was than its reference days; y = % more or fewer rentals than the reference days. This compares the same weekday within a year and reduces the influence of slow seasonal changes. Other weather conditions can still differ. **Dry comparison:** no rainy hour on the day and on both reference days. **Level:** 100 = average day of that year. All coefficients are descriptive; neighbouring days are not independent, so no p-values are given.
        """),
        mo.md("**1. Same weekday one week before and after**"), mo.Html(checks.round(2).to_html()),
        mo.md("**2. Temperature on days without rainy hours**"), mo.Html(temp_split.round(2).to_html()),
        mo.md("**3. Misty against clear days, both without rainy hours**"), mo.Html(mist_check.round(1).to_html()),
    ])
    return checks, mist_check


if __name__ == "__main__":
    app.run()
