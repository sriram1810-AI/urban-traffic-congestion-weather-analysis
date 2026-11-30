
"""
STEP 2: EXPLORATORY DATA ANALYSIS (METR-LA)

Analyses:
1. Overall traffic speed patterns
2. Hourly traffic profiles
3. Weekday vs weekend comparisons
4. Day-of-week traffic patterns
5. Morning and evening peak congestion
6. Sensor-level congestion hotspots

Input:
    out/speed.pkl
    datasets/metr_la_speed_wide.csv.gz
    datasets/metr_la_sensor_summary.csv

Output:
    results/metrla_eda.json
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS AND SETTINGS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "datasets"
OUT_DIR = PROJECT_ROOT / "out"
RESULTS_DIR = PROJECT_ROOT / "results"

EXPECTED_SENSORS = 207
CONGESTION_THRESHOLD_MPH = 35.0

DAY_NAMES = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


# --------------------------------------------------
# 2. LOAD AND VALIDATE TRAFFIC DATA
# --------------------------------------------------

def load_speed_data():

    pkl_path = OUT_DIR / "speed.pkl"
    csv_path = DATA_DIR / "metr_la_speed_wide.csv.gz"

    if pkl_path.exists():
        print(f"Loading prepared data: {pkl_path}")
        df = pd.read_pickle(pkl_path)

    elif csv_path.exists():
        print(f"Loading original data: {csv_path}")
        df = pd.read_csv(csv_path)

    else:
        raise FileNotFoundError(
            "METR-LA traffic dataset was not found."
        )

    if "timestamp" not in df.columns:
        raise ValueError(
            "METR-LA dataset must contain timestamp."
        )

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    if df["timestamp"].isna().any():
        raise ValueError(
            "METR-LA contains invalid timestamps."
        )

    df = (
        df.sort_values("timestamp")
        .drop_duplicates(subset=["timestamp"])
        .reset_index(drop=True)
    )

    sensor_cols = [
        col for col in df.columns
        if col != "timestamp"
    ]

    if len(sensor_cols) != EXPECTED_SENSORS:
        raise ValueError(
            f"Expected {EXPECTED_SENSORS} sensors, "
            f"but found {len(sensor_cols)}."
        )

    df[sensor_cols] = df[sensor_cols].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Replace infinite readings with missing values.
    df[sensor_cols] = df[sensor_cols].replace(
        [np.inf, -np.inf],
        np.nan
    )

    if df[sensor_cols].notna().sum().sum() == 0:
        raise ValueError(
            "METR-LA contains no valid sensor readings."
        )

    return df, sensor_cols


# --------------------------------------------------
# 3. SAFE NUMERIC CONVERSION FOR JSON
# --------------------------------------------------

def safe_float(value):

    if pd.isna(value):
        return None

    value = float(value)

    if not np.isfinite(value):
        return None

    return value


def indexed_values(series):

    return {
        str(index): safe_float(value)
        for index, value in series.items()
    }


def named_values(series):

    return {
        DAY_NAMES[int(index)]: safe_float(value)
        for index, value in series.items()
    }


# --------------------------------------------------
# 4. CALCULATE NETWORK-LEVEL METRICS
# --------------------------------------------------

def calculate_network_metrics(speed_values):

    network_speed = speed_values.mean(axis=1)

    valid_readings = speed_values.notna().sum(axis=1)

    congested_readings = (
        speed_values < CONGESTION_THRESHOLD_MPH
    ).sum(axis=1)

    congestion_pct = (
        congested_readings
        .div(valid_readings.replace(0, np.nan))
        * 100.0
    )

    return network_speed, congestion_pct


# --------------------------------------------------
# 5. PEAK PERIOD ANALYSIS
# --------------------------------------------------

def peak_period_summary(
    mask,
    network_speed,
    congestion_pct
):

    return {
        "mean_speed_mph": safe_float(
            network_speed[mask].mean()
        ),

        "congestion_pct": safe_float(
            congestion_pct[mask].mean()
        ),

        "observations": int(mask.sum()),
    }


# --------------------------------------------------
# 6. SENSOR-LEVEL HOTSPOT ANALYSIS
# --------------------------------------------------

def calculate_hotspots(speed_values, sensor_cols):

    sensor_mean_speed = speed_values.mean(axis=0)

    sensor_std_speed = speed_values.std(axis=0)

    valid_readings = speed_values.notna().sum(axis=0)

    congested_readings = (
        speed_values < CONGESTION_THRESHOLD_MPH
    ).sum(axis=0)

    sensor_congestion_pct = (
        congested_readings
        .div(valid_readings.replace(0, np.nan))
        * 100.0
    )

    hotspot_df = pd.DataFrame({

        "sensor_id": sensor_cols,

        "mean_speed_mph": sensor_mean_speed.values,

        "std_speed_mph": sensor_std_speed.values,

        "congestion_pct": sensor_congestion_pct.values,

        "valid_observations": valid_readings.values,

    })

    # Merge sensor metadata when available.
    summary_path = DATA_DIR / "metr_la_sensor_summary.csv"

    if summary_path.exists():

        summary_df = pd.read_csv(summary_path)

        if "sensor_id" not in summary_df.columns:
            raise ValueError(
                "Sensor summary must contain sensor_id."
            )

        summary_df["sensor_id"] = (
            summary_df["sensor_id"].astype(str)
        )

        hotspot_df["sensor_id"] = (
            hotspot_df["sensor_id"].astype(str)
        )

        if summary_df["sensor_id"].duplicated().any():
            raise ValueError(
                "Sensor summary contains duplicate sensor IDs."
            )

        merge_cols = [
            col for col in summary_df.columns
            if col == "sensor_id"
            or col not in hotspot_df.columns
        ]

        hotspot_df = hotspot_df.merge(
            summary_df[merge_cols],
            on="sensor_id",
            how="left",
            validate="one_to_one"
        )

    hotspot_df = hotspot_df.sort_values(
        "congestion_pct",
        ascending=False,
        na_position="last"
    )

    return hotspot_df


# --------------------------------------------------
# 7. MAIN EXPLORATORY DATA ANALYSIS
# --------------------------------------------------

def main():

    print("=" * 55)
    print("METR-LA EXPLORATORY DATA ANALYSIS")
    print("=" * 55)

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load traffic data.
    speed_df, sensor_cols = load_speed_data()

    print(
        f"\nLoaded {len(speed_df):,} timestamps "
        f"and {len(sensor_cols)} sensors."
    )

    # Treat zero speed readings as missing sensor dropouts,
    # following the project's existing preprocessing convention.
    speed_values = speed_df[sensor_cols].replace(
        0,
        np.nan
    )

    # Calculate network-level metrics.
    network_speed, congestion_pct_by_time = (
        calculate_network_metrics(speed_values)
    )

    # Temporal features.
    timestamps = speed_df["timestamp"]

    hours = timestamps.dt.hour

    days = timestamps.dt.dayofweek

    is_weekday = days < 5

    # --------------------------------------------------
    # HOURLY TRAFFIC PROFILES
    # --------------------------------------------------

    overall_hourly_speed = (
        network_speed.groupby(hours).mean()
    )

    weekday_hourly_speed = (
        network_speed[is_weekday]
        .groupby(hours[is_weekday])
        .mean()
    )

    weekend_hourly_speed = (
        network_speed[~is_weekday]
        .groupby(hours[~is_weekday])
        .mean()
    )

    overall_hourly_congestion = (
        congestion_pct_by_time.groupby(hours).mean()
    )

    weekday_hourly_congestion = (
        congestion_pct_by_time[is_weekday]
        .groupby(hours[is_weekday])
        .mean()
    )

    weekend_hourly_congestion = (
        congestion_pct_by_time[~is_weekday]
        .groupby(hours[~is_weekday])
        .mean()
    )

    # --------------------------------------------------
    # DAY-OF-WEEK ANALYSIS
    # --------------------------------------------------

    daily_speed = network_speed.groupby(days).mean()

    daily_congestion = (
        congestion_pct_by_time.groupby(days).mean()
    )

    # --------------------------------------------------
    # PEAK-HOUR ANALYSIS
    # --------------------------------------------------

    morning_peak_hours = [7, 8, 9]

    evening_peak_hours = [16, 17, 18, 19]

    off_peak_hours = [0, 1, 2, 3, 4, 5, 22, 23]

    morning_mask = (
        is_weekday & hours.isin(morning_peak_hours)
    )

    evening_mask = (
        is_weekday & hours.isin(evening_peak_hours)
    )

    off_peak_mask = (
        is_weekday & hours.isin(off_peak_hours)
    )

    peak_periods = {

        "weekday_morning_peak": peak_period_summary(
            morning_mask,
            network_speed,
            congestion_pct_by_time
        ),

        "weekday_evening_peak": peak_period_summary(
            evening_mask,
            network_speed,
            congestion_pct_by_time
        ),

        "weekday_off_peak": peak_period_summary(
            off_peak_mask,
            network_speed,
            congestion_pct_by_time
        ),

    }

    # --------------------------------------------------
    # SENSOR HOTSPOTS
    # --------------------------------------------------

    hotspot_df = calculate_hotspots(
        speed_values,
        sensor_cols
    )

    top_hotspots = (
        hotspot_df.head(20)
        .replace({np.nan: None})
        .to_dict(orient="records")
    )

    # --------------------------------------------------
    # COMPILE RESULTS
    # --------------------------------------------------

    results = {

        "dataset": "METR-LA",

        "number_of_timestamps": int(len(speed_df)),

        "number_of_sensors": int(len(sensor_cols)),

        "start_timestamp": str(
            speed_df["timestamp"].min()
        ),

        "end_timestamp": str(
            speed_df["timestamp"].max()
        ),

        "congestion_threshold_mph": (
            CONGESTION_THRESHOLD_MPH
        ),

        "overall_hourly_speed_mph": indexed_values(
            overall_hourly_speed
        ),

        "weekday_hourly_speed_mph": indexed_values(
            weekday_hourly_speed
        ),

        "weekend_hourly_speed_mph": indexed_values(
            weekend_hourly_speed
        ),

        "overall_hourly_congestion_pct": indexed_values(
            overall_hourly_congestion
        ),

        "weekday_hourly_congestion_pct": indexed_values(
            weekday_hourly_congestion
        ),

        "weekend_hourly_congestion_pct": indexed_values(
            weekend_hourly_congestion
        ),

        "day_of_week_speed_mph": named_values(
            daily_speed
        ),

        "day_of_week_congestion_pct": named_values(
            daily_congestion
        ),

        "peak_periods": peak_periods,

        "top_congestion_hotspots": top_hotspots,

    }

    # --------------------------------------------------
    # SAVE RESULTS
    # --------------------------------------------------

    results_path = RESULTS_DIR / "metrla_eda.json"

    with results_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=2,
            allow_nan=False
        )

    # --------------------------------------------------
    # DISPLAY SUMMARY
    # --------------------------------------------------

    print("\nPEAK PERIOD RESULTS")

    for period, metrics in peak_periods.items():

        print(f"\n{period}")

        print(
            f"Mean speed: {metrics['mean_speed_mph']} mph"
        )

        print(
            f"Congestion: {metrics['congestion_pct']}%"
        )

    print("\nTOP 5 CONGESTION HOTSPOTS")

    print(
        hotspot_df[
            [
                "sensor_id",
                "mean_speed_mph",
                "congestion_pct"
            ]
        ].head(5).to_string(index=False)
    )

    print(
        f"\nEDA results saved to: {results_path}"
    )

    print("\nMETR-LA EDA COMPLETED SUCCESSFULLY.")


# --------------------------------------------------
# 8. EXECUTION
# --------------------------------------------------

if __name__ == "__main__":
    main()
