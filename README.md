# Understanding Urban Traffic Congestion Patterns and Their Relationship with Weather in Los Angeles

## 1. Project Overview

**Project type:** Descriptive Data Analysis

This project focuses exclusively on descriptive data analysis. It does not train machine-learning models, predict future traffic conditions, or establish causal relationships between weather and traffic congestion.

### Aim

To analyze historical traffic congestion patterns in Los Angeles, identify time-based trends and congestion hotspots across traffic sensors, summarize corresponding weather conditions, and explore descriptive associations between hourly traffic summaries and weather variables.

## 2. Datasets

### 2.1 METR-LA Traffic Dataset

The METR-LA dataset contains historical traffic speed measurements collected from road sensors in the Los Angeles metropolitan area.

- **Number of sensors:** 207
- **Number of observations:** 34,272 timestamps at five-minute intervals
- **Coverage:** 1 March 2012, 00:00 to 27 June 2012, 23:55
- **Files:**
  - `datasets/metr_la_speed_wide.csv.gz`
  - `datasets/metr_la_adjacency.csv`
  - `datasets/metr_la_sensor_summary.csv`

The dataset is associated with the METR-LA/DCRNN research-data ecosystem. The software licence of the DCRNN repository does not automatically establish the redistribution licence of the dataset itself. Dataset terms should therefore be verified independently before publicly redistributing the raw data.

### 2.2 Open-Meteo Historical Weather Dataset

Historical weather data was obtained from Open-Meteo.

- **Number of records:** 2,856 hourly records
- **Coverage:** 1 March 2012, 00:00 to 27 June 2012, 23:00
- **Grid point:** 34.059753° N, 118.2375° W
- **Elevation:** 91 metres
- **Timezone label:** America/Los_Angeles

The weather variables include:

- Temperature (°C)
- Relative humidity (%)
- Dew point (°C)
- Precipitation (mm)
- Wind speed (km/h)
- Wind direction (degrees)
- Mean sea-level pressure (hPa)
- Cloud cover (%)

The original weather export is preserved as `datasets/open_meteo_weather_2012_original.csv`, while the normalized analysis file is `datasets/los_angeles_weather_2012.csv`.

**Weather-data limitation:** The weather dataset represents gridded historical weather information at a single location. It does not contain direct weather observations from each of the 207 traffic sensors. The exact API request URL and model selector were not preserved in the supplied export.

## 3. Methodology

The project follows these steps:

1. **Data validation:** Check timestamps, sensor count, duplicate records, missing values, and data consistency.
2. **Traffic preprocessing:** Treat non-finite and zero traffic-speed readings as missing, following the project's existing METR-LA preprocessing convention.
3. **Congestion definition:** Define a reading as congested when its valid speed is below 35 mph. This is an operational threshold selected for this project.
4. **Temporal traffic analysis:** Examine mean speed and congestion share by hour of day, weekday versus weekend, and day of the week.
5. **Sensor-level analysis:** Compare sensors to identify locations with higher congestion shares.
6. **Weather analysis:** Summarize hourly weather variables and examine daily weather trends.
7. **Traffic-weather integration:** Aggregate five-minute traffic observations into hourly network summaries and join them to weather records using matching hourly timestamps.
8. **Rainy and dry comparison:** Compare traffic conditions during rainy hours (precipitation greater than 0 mm) and dry hours (precipitation equal to 0 mm).
9. **Correlation analysis:** Calculate Spearman rank correlations between hourly traffic summaries and weather variables. Raw and time-adjusted results are examined where available.
10. **Data-quality and sensitivity checks:** Examine zero readings, missing traffic hours, and the sensitivity of results to days with a high proportion of zero readings.

All findings are descriptive. The analysis does not establish that weather causes traffic congestion.

## 4. Setup Instructions — Windows PowerShell

Open PowerShell and navigate to the project directory:

```powershell
cd Traffic_Congestion_Project
```

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate the environment:

```powershell
.venv\Scripts\Activate.ps1
```

Upgrade pip:

```powershell
py -m pip install --upgrade pip
```

Install the required packages:

```powershell
py -m pip install -r code\requirements.txt
```

If the `py` command is unavailable, install Python 3.11 or a later compatible version and enable the Python launcher during installation.

## 5. Running the Analysis

Run the following scripts sequentially from the project root directory:

```powershell
py code\01_prepare.py
py code\02_metrla_eda.py
py code\03_weather_analysis.py
py code\04_traffic_weather_analysis.py
py code\05_visualizations.py
py code\06_data_quality_and_time_adjusted_check.py
```

**Important:** Do not run `code\build_report.py`. It generates an older draft report and may overwrite the corrected research paper.

The corrected report files are:

- `Traffic_Congestion_Research_Paper.docx`
- `Traffic_Congestion_Research_Paper.pdf`

## 6. Main Project Outputs

### 6.1 Results

| File | Description |
|---|---|
| `results/metrla_eda.json` | Traffic temporal patterns and sensor hotspot summaries |
| `results/weather_eda.json` | Weather data summaries |
| `results/weather_daily_summary.csv` | Daily weather summaries |
| `results/traffic_weather_analysis.json` | Matched-hour rainy/dry comparisons and Spearman correlation results |
| `results/hourly_traffic_weather_analysis.csv` | Hourly traffic and weather analysis dataset |
| `results/traffic_weather_hour_of_day.csv` | Traffic-weather summaries by hour of day |
| `results/data_quality_and_adjusted_check.json` | Data-quality audit, time-adjusted analysis, and sensitivity-check results |

### 6.2 Figures

| File | Description |
|---|---|
| `figures/fig1_traffic_profiles.png` | Weekday and weekend traffic profiles |
| `figures/fig2_congestion_hotspots.png` | Ranking of congestion hotspots across sensors |
| `figures/fig3_weather_trends.png` | Daily weather trends |
| `figures/fig4_weather_traffic_relationships.png` | Scatterplots showing traffic-weather relationships |
| `figures/fig5_rainy_dry_comparison.png` | Descriptive comparison of rainy and dry hours |
| `figures/fig6_time_adjusted_rain_check.png` | Time-adjusted correlation and rainy-hour analysis |

### 6.3 Final Report

- `Traffic_Congestion_Research_Paper.docx`
- `Traffic_Congestion_Research_Paper.pdf`

These files contain the corrected research paper.

## 7. Key Observations

The following observations were obtained from the supplied project data:

### 7.1 Traffic Patterns

- Weekday morning peak mean speed: approximately **52.00 mph**.
- Weekday evening peak mean speed: approximately **50.72 mph**.
- Weekday off-peak mean speed: approximately **61.22 mph**.

These results indicate lower average speeds during weekday peak periods compared with off-peak periods.

### 7.2 Congestion Hotspots

- Sensor **771667** has the highest reported congestion share.
- Approximately **75.05%** of its valid readings are below the project's 35 mph congestion threshold.

### 7.3 Rainy and Dry Hour Comparison

After matching hourly traffic summaries with weather records:

- Rainy hours with valid traffic data: **106**.
- Dry hours with valid traffic data: **2,612**.
- Weather hours excluded because no valid traffic data was available: **138**.
- Mean network speed during rainy hours: approximately **57.88 mph**.
- Mean network speed during dry hours: approximately **58.47 mph**.

The mean congestion shares do not follow the same direction as the mean-speed comparison. Therefore, the results do not indicate a simple or consistent relationship between rainfall and congestion.

These comparisons are descriptive and should not be interpreted as evidence of a causal effect of rainfall.

## 8. Limitations

The following limitations should be considered when interpreting the results:

1. **Limited study period:** The analysis covers only March to June 2012. The findings may not represent traffic patterns throughout the entire year or current Los Angeles traffic conditions.
2. **Single weather grid point:** Weather information represents one grid point rather than separate weather measurements for all 207 traffic sensors.
3. **Hourly aggregation:** Aggregating five-minute traffic measurements into hourly summaries may hide short-term fluctuations and sensor-specific variations.
4. **Project-defined congestion threshold:** The 35 mph threshold is an operational definition selected for this study and is not necessarily a universal definition of traffic congestion.
5. **Correlation limitations:** Raw Spearman correlations may reflect time-of-day and seasonal patterns rather than direct relationships between weather and traffic. Time-adjusted results should also be interpreted cautiously.
6. **Temporal dependence:** Consecutive hourly observations are not necessarily independent, which can affect the interpretation of correlation results.
7. **Timestamp limitations:** The supplied local-clock timestamps do not include per-row UTC offsets. Consequently, daylight-saving-time transitions cannot be reconstructed conclusively from the CSV files alone.
8. **Weather-data limitations:** Historical gridded weather data may not represent the exact conditions experienced at individual road sensors.
9. **Data availability:** Hours without valid traffic readings are excluded from the traffic-weather comparison.

## 9. References

1. Open-Meteo. *Historical Weather API*. https://open-meteo.com/en/docs/historical-weather-api
2. Open-Meteo. *Historical Weather API Specification*. https://github.com/open-meteo/open-meteo/blob/main/openapi/historical-weather.yml
3. Li, Y., Yu, R., Shahabi, C., and Liu, Y. (2018). *Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting*. International Conference on Learning Representations (ICLR). https://arxiv.org/abs/1707.01926
4. Yu, B., Yin, H., and Zhu, Z. (2018). *Spatio-Temporal Graph Convolutional Networks: A Deep Learning Framework for Traffic Forecasting*. Proceedings of the Twenty-Seventh International Joint Conference on Artificial Intelligence. https://www.ijcai.org/proceedings/2018/0505.pdf

## 10. Before Submission

Before submitting the project, ensure that the research paper contains the following completed information:

- Team member names and university IDs.
- Instructor's name.
- Course name.
- Submission date.
- Actual contribution of each team member.

Do not submit the report with bracketed placeholders or incomplete contribution details. Ensure that the contribution table accurately reflects the work performed by each team member.

