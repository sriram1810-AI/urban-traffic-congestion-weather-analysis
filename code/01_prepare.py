
from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "datasets"
OUT = ROOT / "out"


# --------------------------------------------------
# 2. DATASET FILES
# --------------------------------------------------

REQUIRED_FILES = [
    "metr_la_speed_wide.csv.gz",
    "metr_la_adjacency.csv",
    "metr_la_sensor_summary.csv",
    "los_angeles_weather_2012.csv",
]


# --------------------------------------------------
# 3. VALIDATE REQUIRED FILES
# --------------------------------------------------

def validate_files():

    missing = [
        filename
        for filename in REQUIRED_FILES
        if not (DATA / filename).is_file()
    ]

    if missing:
        raise FileNotFoundError(
            "Missing required dataset files:\n"
            + "\n".join(missing)
        )


# --------------------------------------------------
# 4. PREPARE METR-LA TRAFFIC DATA
# --------------------------------------------------

def prepare_metr_la():

    print("\nPreparing METR-LA traffic data...")

    speed = pd.read_csv(
        DATA / "metr_la_speed_wide.csv.gz"
    )

    if "timestamp" not in speed.columns:
        raise ValueError(
            "METR-LA dataset must contain a timestamp column."
        )

    speed["timestamp"] = pd.to_datetime(
        speed["timestamp"],
        errors="raise"
    )

    speed = (
        speed
        .sort_values("timestamp")
        .drop_duplicates(subset=["timestamp"])
        .reset_index(drop=True)
    )

    sensors = [
        column
        for column in speed.columns
        if column != "timestamp"
    ]

    if len(sensors) != 207:
        raise ValueError(
            f"Expected 207 METR-LA sensors, "
            f"but found {len(sensors)}."
        )

    # Convert sensor readings to numeric values.
    speed[sensors] = speed[sensors].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Reject infinite values.
    values = speed[sensors].to_numpy(dtype=np.float32)

    if np.isinf(values).any():
        raise ValueError(
            "METR-LA contains infinite speed values."
        )

    # Save prepared traffic data.
    speed.to_pickle(
        OUT / "speed.pkl"
    )

    print(
        f"METR-LA prepared: {len(speed):,} timestamps "
        f"x {len(sensors)} sensors"
    )

    print(
        f"Date range: {speed['timestamp'].min()} "
        f"to {speed['timestamp'].max()}"
    )

    return speed


# --------------------------------------------------
# 5. PREPARE METR-LA ADJACENCY MATRIX
# --------------------------------------------------

def prepare_metr_la_adjacency():

    print("\nPreparing METR-LA adjacency matrix...")

    adjacency = pd.read_csv(
        DATA / "metr_la_adjacency.csv",
        index_col=0
    )

    matrix = adjacency.to_numpy(
        dtype=np.float32
    )

    if matrix.shape != (207, 207):
        raise ValueError(
            f"Expected adjacency matrix of size 207x207, "
            f"found {matrix.shape}."
        )

    if not np.isfinite(matrix).all():
        raise ValueError(
            "METR-LA adjacency matrix contains invalid values."
        )

    np.save(
        OUT / "adj.npy",
        matrix
    )

    print("METR-LA adjacency matrix validated and saved.")


# --------------------------------------------------
# 6. PREPARE LOS ANGELES WEATHER DATA
# --------------------------------------------------

def prepare_weather():
    """Validate and preserve matching-period Open-Meteo hourly weather."""
    print("\\nPreparing matching-period Los Angeles weather data...")
    path = DATA / "los_angeles_weather_2012.csv"
    weather = pd.read_csv(path, parse_dates=["datetime"])
    required = ["datetime", "temperature_c", "relative_humidity_pct",
                "dew_point_c", "precipitation_mm", "wind_speed_kmh",
                "wind_direction_deg", "pressure_hpa", "cloud_cover_pct"]
    missing = [c for c in required if c not in weather.columns]
    if missing:
        raise ValueError(f"Weather file missing columns: {missing}")
    if weather["datetime"].isna().any():
        raise ValueError("Weather file contains invalid timestamps.")
    if weather["datetime"].duplicated().any():
        raise ValueError("Weather file contains duplicate hourly timestamps.")
    if not weather["datetime"].is_monotonic_increasing:
        weather = weather.sort_values("datetime").reset_index(drop=True)
    expected_start = pd.Timestamp("2012-03-01 00:00:00")
    expected_end = pd.Timestamp("2012-06-27 23:00:00")
    if weather["datetime"].min() != expected_start or weather["datetime"].max() != expected_end:
        raise ValueError("Weather date range does not match expected METR-LA period.")
    if weather[required[1:]].isna().any().any():
        raise ValueError("Weather variables contain missing values; inspect before descriptive analysis.")
    weather.to_csv(OUT / "los_angeles_weather_2012.csv", index=False)
    print(f"Weather validated: {len(weather):,} hourly rows; {weather.datetime.min()} to {weather.datetime.max()}")
    return weather


# --------------------------------------------------
# 8. MAIN EXECUTION
# --------------------------------------------------

def main():

    print("=" * 55)
    print("LOS ANGELES TRAFFIC CONGESTION PROJECT")
    print("DATA PREPARATION AND VALIDATION")
    print("=" * 55)

    OUT.mkdir(
        parents=True,
        exist_ok=True
    )

    validate_files()

    prepare_metr_la()

    prepare_metr_la_adjacency()

    prepare_weather()

    print("\n" + "=" * 55)
    print("DATA PREPARATION COMPLETED SUCCESSFULLY")
    print("=" * 55)

    print("\nGenerated files:")

    for file in sorted(OUT.iterdir()):
        if file.is_file():
            print(f" - {file.name}")

    print(
        "\nImportant: METR-LA traffic is from March-June 2012, "
        "and the hourly weather data covers the same calendar period. "
        "Traffic and weather are aligned for descriptive hourly association analysis."
    )


if __name__ == "__main__":
    main()
