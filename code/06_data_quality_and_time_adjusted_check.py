
"""
Verification add-on: data-quality audit + time-of-day-adjusted
descriptive check.

Descriptive only. No model is trained; no causal claim is made.

Run from project root:
    python code/06_data_quality_and_time_adjusted_check.py

Outputs:
    results/data_quality_and_adjusted_check.json
    figures/fig6_time_adjusted_rain_check.png
"""

from pathlib import Path
import json

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. Project paths and input validation
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "datasets"
RES = ROOT / "results"
FIG = ROOT / "figures"

RES.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)

traffic_file = DATA / "metr_la_speed_wide.csv.gz"
hourly_file = RES / "hourly_traffic_weather_analysis.csv"

if not traffic_file.exists():
    raise FileNotFoundError(f"Traffic dataset not found: {traffic_file}")

if not hourly_file.exists():
    raise FileNotFoundError(
        f"Hourly analysis file not found: {hourly_file}. "
        "Run 04_traffic_weather_analysis.py first."
    )


# --------------------------------------------------
# A. Data-quality audit of raw METR-LA
# --------------------------------------------------

raw = pd.read_csv(
    traffic_file,
    parse_dates=["timestamp"]
)

S = [c for c in raw.columns if c != "timestamp"]

if not S:
    raise ValueError("No traffic sensor columns were found.")

zero = raw[S].eq(0)

total_readings = int(raw[S].size)
zero_readings = int(zero.sum().sum())

dq = {
    "total_readings": total_readings,
    "zero_readings": zero_readings,
    "zero_readings_pct": float(
        zero_readings / total_readings * 100
    ),
    "timestamps_total": int(len(raw)),
    "timestamps_all_sensors_zero": int(
        zero.all(axis=1).sum()
    ),
    "timestamps_all_sensors_zero_pct": float(
        zero.all(axis=1).mean() * 100
    ),
    "per_sensor_zero_pct_min": float(
        zero.mean().min() * 100
    ),
    "per_sensor_zero_pct_max": float(
        zero.mean().max() * 100
    ),
    "max_speed_mph": float(
        raw[S].max().max()
    ),
}


# --------------------------------------------------
# B. Hours excluded from matched analysis
# --------------------------------------------------

m = pd.read_csv(
    hourly_file,
    parse_dates=["datetime"]
)

no_data = m["network_mean_speed_mph"].isna()

dq["weather_hours"] = int(len(m))

dq["hours_without_valid_traffic"] = int(
    no_data.sum()
)

dq["hours_without_valid_traffic_that_were_rainy"] = int(
    (
        no_data &
        (m["precipitation_mm"] > 0)
    ).sum()
)

dq["hours_analysed"] = int((~no_data).sum())

a = m.loc[~no_data].copy()

if a.empty:
    raise ValueError(
        "No valid matched traffic-weather observations found."
    )

a["hour"] = a["datetime"].dt.hour
a["weekday"] = a["datetime"].dt.dayofweek < 5
a["rainy"] = a["precipitation_mm"] > 0

dq["rainy_hours_analysed"] = int(a["rainy"].sum())
dq["dry_hours_analysed"] = int((~a["rainy"]).sum())


# --------------------------------------------------
# C. Time-of-day composition of rainy vs dry hours
# --------------------------------------------------

rainy_data = a.loc[a["rainy"]]
dry_data = a.loc[~a["rainy"]]

comp = {
    "rainy_share_on_weekdays_pct": float(
        rainy_data["weekday"].mean() * 100
    ),
    "dry_share_on_weekdays_pct": float(
        dry_data["weekday"].mean() * 100
    ),
    "rainy_hours_in_weekday_morning_peak_07_09": int(
        (
            a["hour"].isin([7, 8, 9]) &
            a["weekday"] &
            a["rainy"]
        ).sum()
    ),
    "rainy_hours_in_weekday_evening_peak_16_19": int(
        (
            a["hour"].isin([16, 17, 18, 19]) &
            a["weekday"] &
            a["rainy"]
        ).sum()
    ),
}


# --------------------------------------------------
# D. Hour-of-day x weekday/weekend comparison
# --------------------------------------------------

rows = []

for (hour, weekday), group in a.groupby(
    ["hour", "weekday"]
):
    rainy = group[group["rainy"]]
    dry = group[~group["rainy"]]

    if len(rainy) > 0 and len(dry) > 0:
        rows.append({
            "hour": int(hour),
            "weekday": bool(weekday),
            "rainy_n": int(len(rainy)),
            "dry_n": int(len(dry)),
            "diff_speed": (
                rainy["network_mean_speed_mph"].mean()
                - dry["network_mean_speed_mph"].mean()
            ),
            "diff_cong": (
                rainy["congested_reading_share_pct"].mean()
                - dry["congested_reading_share_pct"].mean()
            )
        })

st = pd.DataFrame(rows)

if st.empty:
    raise ValueError(
        "No hour-of-day and weekday/weekend groups "
        "contain both rainy and dry observations."
    )

matched = {
    "strata_used": int(len(st)),
    "rainy_hours_covered": int(st["rainy_n"].sum()),
    "weighted_mean_speed_diff_mph": float(
        np.average(
            st["diff_speed"],
            weights=st["rainy_n"]
        )
    ),
    "weighted_mean_congestion_diff_pct_points": float(
        np.average(
            st["diff_cong"],
            weights=st["rainy_n"]
        )
    ),
    "strata_with_lower_speed_in_rain": int(
        (st["diff_speed"] < 0).sum()
    ),
}


# --------------------------------------------------
# E. Spearman correlations after time adjustment
# --------------------------------------------------

a["res_speed"] = (
    a["network_mean_speed_mph"]
    - a.groupby(
        ["hour", "weekday"]
    )["network_mean_speed_mph"].transform("mean")
)

a["res_cong"] = (
    a["congested_reading_share_pct"]
    - a.groupby(
        ["hour", "weekday"]
    )["congested_reading_share_pct"].transform("mean")
)

weather_variables = [
    "temperature_c",
    "relative_humidity_pct",
    "dew_point_c",
    "precipitation_mm",
    "wind_speed_kmh",
    "pressure_hpa",
    "cloud_cover_pct"
]

for column in weather_variables:
    if column not in a.columns:
        raise KeyError(
            f"Required weather variable missing: {column}"
        )

adj = {}

for column in weather_variables:
    x = spearmanr(a[column], a["res_speed"])
    y = spearmanr(a[column], a["res_cong"])

    adj[column] = {
        "rho_speed": float(x.statistic),
        "p_speed": float(x.pvalue),
        "rho_congestion": float(y.statistic),
        "p_congestion": float(y.pvalue),
        "n": int(len(a))
    }


# --------------------------------------------------
# F. Sensitivity analysis excluding outage days
# --------------------------------------------------

v = raw[S].replace(0, np.nan)

day = raw["timestamp"].dt.date

zero_fraction_by_day = (
    zero.mean(axis=1)
    .groupby(day)
    .mean()
)

bad = set(
    zero_fraction_by_day[
        zero_fraction_by_day > 0.30
    ].index
)

ok = ~day.isin(bad)

network_speed = v.mean(axis=1)
valid_count = v.notna().sum(axis=1)

congested_share = (
    v.lt(35).sum(axis=1)
    / valid_count.replace(0, np.nan)
    * 100
)

hour = raw["timestamp"].dt.hour
weekday_mask = raw["timestamp"].dt.dayofweek < 5

sens = {
    "outage_days_gt30pct_zero": sorted(
        str(date) for date in bad
    )
}

for name, hours in [
    ("weekday_morning_peak", [7, 8, 9]),
    ("weekday_evening_peak", [16, 17, 18, 19]),
    ("weekday_off_peak", [0, 1, 2, 3, 4, 5, 22, 23])
]:

    mask = weekday_mask & hour.isin(hours) & ok

    sens[name] = {
        "mean_speed_mph": float(
            network_speed[mask].mean()
        ),
        "congestion_pct": float(
            congested_share[mask].mean()
        )
    }

share_all = (
    v.lt(35).sum()
    / v.notna().sum()
    * 100
)

share_ok = (
    v[ok].lt(35).sum()
    / v[ok].notna().sum()
    * 100
)

sens["top10_hotspots_unchanged"] = bool(
    set(share_all.nlargest(10).index)
    == set(share_ok.nlargest(10).index)
)

sens["sensor_771667_congestion_pct_excluding_outage_days"] = (
    float(share_ok["771667"])
)


# --------------------------------------------------
# G. Combine and save verification results
# --------------------------------------------------

out = {
    "data_quality": dq,
    "rain_composition": comp,
    "hour_matched_rain_vs_dry": matched,
    "spearman_after_hour_adjustment": adj,
    "sensitivity_excluding_outage_days": sens,
    "note": (
        "Descriptive checks only. Hourly values are "
        "temporally dependent; p-values are not "
        "independent-sample evidence."
    )
}

json_file = RES / "data_quality_and_adjusted_check.json"

json_file.write_text(
    json.dumps(out, indent=2),
    encoding="utf-8"
)


# --------------------------------------------------
# H. Figure 6: raw vs adjusted Spearman correlations
# --------------------------------------------------

raw_rho = {
    column: spearmanr(
        a[column],
        a["network_mean_speed_mph"]
    ).statistic
    for column in adj
}

labels = [
    "Temperature",
    "Humidity",
    "Dew point",
    "Precipitation",
    "Wind speed",
    "Pressure",
    "Cloud cover"
]

x = np.arange(len(labels))
width = 0.38

fig, ax = plt.subplots(figsize=(9, 4.2))

ax.bar(
    x - width / 2,
    [raw_rho[column] for column in adj],
    width,
    label="Raw (as in Table 9)"
)

ax.bar(
    x + width / 2,
    [adj[column]["rho_speed"] for column in adj],
    width,
    label="After removing hour x weekday/weekend means"
)

ax.axhline(0, color="black", linewidth=0.8)

ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=20)

ax.set_ylabel(
    "Spearman rho with network mean speed"
)

ax.legend()
ax.grid(alpha=0.25, axis="y")

ax.set_title(
    "Weather-speed rank association before and after "
    "time-of-day adjustment"
)

fig.tight_layout()

figure_file = FIG / "fig6_time_adjusted_rain_check.png"

fig.savefig(
    figure_file,
    dpi=180,
    bbox_inches="tight"
)

plt.close(fig)


# --------------------------------------------------
# I. Final output
# --------------------------------------------------

print("Verification completed successfully.")
print(f"JSON results saved to: {json_file}")
print(f"Figure 6 saved to: {figure_file}")
print()
print(json.dumps(out, indent=2)[:5000])
