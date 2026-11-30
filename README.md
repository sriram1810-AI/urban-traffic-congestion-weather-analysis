# Understanding Urban Traffic Congestion Patterns and Their Relationship with Weather in Los Angeles

**Project Type:** Descriptive Data Analysis  
**Location:** Los Angeles, California, USA  
**Study Period:** March 1, 2012 – June 27, 2012

---

## 1. Project Overview

Urban traffic congestion is a major challenge in metropolitan cities such as Los Angeles. Traffic conditions vary throughout the day depending on factors such as time, day of the week, road location, and weather conditions.

This project analyzes historical Los Angeles traffic data together with historical weather information to understand congestion patterns, identify congestion hotspots, and explore descriptive relationships between traffic conditions and weather variables.

**Project Scope:** This project focuses exclusively on descriptive data analysis. It does not train machine-learning models, predict future traffic conditions, or establish causal relationships between weather and traffic congestion.

### Problem Statement

To understand when and where urban traffic congestion occurs in Los Angeles and investigate whether weather conditions are descriptively associated with variations in traffic speed.

### Project Objectives

- Identify traffic congestion patterns during different hours of the day.
- Compare weekday and weekend traffic conditions.
- Identify traffic sensors with consistently higher congestion levels.
- Analyze historical weather conditions during the study period.
- Compare traffic conditions during rainy and dry hours.
- Explore statistical associations between traffic speed and weather variables.

---

## 2. Datasets

This project uses two historical datasets: METR-LA traffic data and Open-Meteo historical weather data.

### 2.1 METR-LA Traffic Dataset

The METR-LA dataset contains historical traffic speed measurements collected from road sensors in the Los Angeles metropolitan area.

- **Number of sensors:** 207
- **Observations:** 34,272 timestamps at five-minute intervals.
- **Coverage:** March 1, 2012, 00:00 to June 27, 2012, 23:55.

**Dataset sources:**

- [Original DCRNN GitHub Repository](https://github.com/liyaguang/DCRNN)
- [METR-LA Dataset Download](https://drive.google.com/open?id=10FOTa6HXPqX8Pf5WRoRwcFnW9BrNZEIX)
- [Alternative METR-LA Distribution on Zenodo](https://zenodo.org/records/5146275)

The dataset is associated with the METR-LA/DCRNN research-data ecosystem. The DCRNN software licence does not automatically establish the redistribution licence of the separate dataset. Verify dataset terms before publicly redistributing raw data.

### 2.2 Open-Meteo Historical Weather Dataset

Historical weather information was obtained from Open-Meteo.

- **Number of records:** 2,856 hourly records.
- **Coverage:** March 1, 2012, 00:00 to June 27, 2012, 23:00.
- **Grid point:** 34.059753° N, 118.2375° W.
- **Elevation:** 91 metres.
- **Timezone label:** America/Los_Angeles.

**Dataset sources:**

- [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- [Open-Meteo Historical API Specification](https://github.com/open-meteo/open-meteo/blob/main/openapi/historical-weather.yml)

Weather variables include:

- Temperature (°C)
- Relative humidity (%)
- Dew point (°C)
- Precipitation (mm)
- Wind speed (km/h)
- Wind direction (degrees)
- Mean sea-level pressure (hPa)
- Cloud cover (%)

**Weather-data limitation:** The weather data represents gridded historical weather information at one location. It does not provide direct weather observations from each traffic sensor. The exact original API request URL and model selector were not preserved in the supplied export.

### 2.3 Data Collection and Preparation

The traffic and weather datasets were obtained from their respective sources and processed before analysis.

The original raw datasets are not included in this GitHub repository. Users must obtain the required files from their respective sources and place them in a `datasets/` directory before running the analysis scripts.

The expected dataset filenames are:

- `metr_la_speed_wide.csv.gz`
- `metr_la_adjacency.csv`
- `metr_la_sensor_summary.csv`
- `open_meteo_weather_2012_original.csv`
- `los_angeles_weather_2012.csv`

The exact filenames and file formats should be retained when preparing the datasets for execution.

---

## 3. Methodology

The project follows a descriptive data analysis workflow.

1. **Data Validation:** Check timestamps, sensor count, duplicate records, missing values, and data consistency.
2. **Traffic Preprocessing:** Treat non-finite and zero traffic-speed readings as missing, following the existing METR-LA preprocessing convention.
3. **Congestion Definition:** Define a traffic reading as congested when its valid speed is below 35 mph. This is an operational threshold selected for this project.
4. **Temporal Traffic Analysis:** Examine mean speed and congestion share by hour of day, weekday versus weekend, and day of the week.
5. **Sensor-Level Analysis:** Compare sensors to identify locations with higher congestion shares.
6. **Weather Analysis:** Summarize hourly weather variables and examine daily weather trends.
7. **Traffic-Weather Integration:** Aggregate five-minute traffic observations into hourly network summaries and join them with weather records using matching hourly timestamps.
8. **Rainy and Dry Comparison:** Compare traffic conditions during rainy hours (precipitation greater than 0 mm) and dry hours (precipitation equal to 0 mm).
9. **Correlation Analysis:** Calculate Spearman rank correlations between hourly traffic summaries and weather variables. Raw and time-adjusted results are examined.
10. **Data Quality and Sensitivity Checks:** Examine zero readings, missing traffic hours, and the sensitivity of results to days with a high proportion of zero readings.

All findings are descriptive. The analysis does not establish that weather causes traffic congestion.

---

## 4. Project Structure

The project is organized as follows:

```text
Traffic_Congestion_Project/
│
├── README.md
├── .gitignore
│
├── code/
│   ├── 01_prepare.py
│   ├── 02_metrla_eda.py
│   ├── 03_weather_analysis.py
│   ├── 04_traffic_weather_analysis.py
│   ├── 05_visualizations.py
│   ├── 06_data_quality_and_time_adjusted_check.py
│   ├── build_report.py
│   └── requirements.txt
│
├── datasets/
│   └── Place the required datasets here
│
├── figures/
│   ├── fig1_traffic_profiles.png
│   ├── fig2_congestion_hotspots.png
│   ├── fig3_weather_trends.png
│   ├── fig4_weather_traffic_relationships.png
│   ├── fig5_rainy_dry_comparison.png
│   └── fig6_time_adjusted_rain_check.png
│
├── results/
│   ├── metrla_eda.json
│   ├── weather_eda.json
│   ├── weather_daily_summary.csv
│   ├── traffic_weather_analysis.json
│   ├── hourly_traffic_weather_analysis.csv
│   ├── traffic_weather_hour_of_day.csv
│   └── data_quality_and_adjusted_check.json
│
└── FINAL_DRAFT_PROJECT_EDS.pdf
```

**Note:** The `datasets/` directory is not currently included in the public repository. It must be created locally after downloading the required data. The project also uses six Python analysis scripts. The report-generation script produces an older draft and should not be used to regenerate the corrected paper.

---

## 5. Installation and Setup

### Requirements

- Python 3.11 or later compatible with the project dependencies.
- Git.
- Visual Studio Code or another Python development environment.

### Windows PowerShell Setup

Clone the repository:

```powershell
git clone https://github.com/sriram1810-AI/urban-traffic-congestion-weather-analysis.git
```

Navigate to the project directory:

```powershell
cd urban-traffic-congestion-weather-analysis
```

Create a virtual environment:

```powershell
py -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

Upgrade pip:

```powershell
py -m pip install --upgrade pip
```

Install dependencies:

```powershell
py -m pip install -r code\requirements.txt
```

Download the required datasets from their respective sources and place the files in the `datasets/` directory.

---

## 6. Running the Analysis

Execute the following scripts sequentially from the project root directory:

### Step 1: Data Preparation

```powershell
py code\01_prepare.py
```

### Step 2: Traffic Exploratory Data Analysis

```powershell
py code\02_metrla_eda.py
```

### Step 3: Weather Analysis

```powershell
py code\03_weather_analysis.py
```

### Step 4: Traffic and Weather Integration

```powershell
py code\04_traffic_weather_analysis.py
```

### Step 5: Generate Visualizations

```powershell
py code\05_visualizations.py
```

### Step 6: Data Quality and Time-Adjusted Analysis

```powershell
py code\06_data_quality_and_time_adjusted_check.py
```

**Important:** Do not run `code\build_report.py`. It generates an older draft report and may overwrite the corrected research paper.

---

## 7. Results and Visualizations

The project generates statistical summaries, analysis files, and visualizations.

### 7.1 Main Results

| Output File | Description |
|---|---|
| `results/metrla_eda.json` | Traffic temporal patterns and sensor hotspot summaries |
| `results/weather_eda.json` | Weather data summaries |
| `results/weather_daily_summary.csv` | Daily weather summaries |
| `results/traffic_weather_analysis.json` | Matched-hour rainy/dry comparisons and Spearman correlation results |
| `results/hourly_traffic_weather_analysis.csv` | Hourly traffic and weather analysis dataset |
| `results/traffic_weather_hour_of_day.csv` | Traffic-weather summaries by hour of day |
| `results/data_quality_and_adjusted_check.json` | Data-quality audit, time-adjusted analysis, and sensitivity-check results |

### 7.2 Visualizations

| Figure | Description |
|---|---|
| Figure 1 | Weekday and weekend traffic profiles |
| Figure 2 | Ranking of congestion hotspots across sensors |
| Figure 3 | Daily weather trends |
| Figure 4 | Traffic-weather relationship scatterplots |
| Figure 5 | Rainy and dry hour comparison |
| Figure 6 | Time-adjusted correlation and rainy-hour analysis |

The generated visualizations are available in the `figures/` directory.

---

## 8. Key Findings

The following observations were obtained from the supplied project data.

### 8.1 Traffic Patterns

- Weekday morning peak mean speed: approximately **52.00 mph**.
- Weekday evening peak mean speed: approximately **50.72 mph**.
- Weekday off-peak mean speed: approximately **61.22 mph**.

These findings indicate lower average traffic speeds during weekday peak periods compared with off-peak periods.

### 8.2 Congestion Hotspots

- Sensor **771667** has the highest reported congestion share.
- Approximately **75.05%** of its valid readings are below the project's 35 mph congestion threshold.

### 8.3 Rainy and Dry Hour Comparison

After matching hourly traffic summaries with weather records:

- Rainy hours with valid traffic data: **106**.
- Dry hours with valid traffic data: **2,612**.
- Weather hours excluded because no valid traffic data was available: **138**.
- Mean network speed during rainy hours: approximately **57.88 mph**.
- Mean network speed during dry hours: approximately **58.47 mph**.

The mean congestion shares do not follow the same direction as the mean-speed comparison. Therefore, the results do not indicate a simple or consistent relationship between rainfall and congestion.

These comparisons are descriptive and should not be interpreted as evidence of a causal effect of rainfall.

---

## 9. Limitations

The following limitations should be considered when interpreting the results:

1. **Limited Study Period:** The analysis covers only March to June 2012. The findings may not represent traffic patterns throughout the entire year or current Los Angeles traffic conditions.
2. **Single Weather Grid Point:** Weather information represents one grid point rather than separate weather measurements for all 207 traffic sensors.
3. **Hourly Aggregation:** Aggregating five-minute traffic measurements into hourly summaries may hide short-term fluctuations and sensor-specific variations.
4. **Project-Defined Congestion Threshold:** The 35 mph threshold is an operational definition selected for this study and is not necessarily a universal definition of traffic congestion.
5. **Correlation Limitations:** Raw Spearman correlations may reflect time-of-day and seasonal patterns rather than direct relationships between weather and traffic. Time-adjusted results should also be interpreted cautiously.
6. **Temporal Dependence:** Consecutive hourly observations are not necessarily independent, which can affect the interpretation of correlation results.
7. **Timestamp Limitations:** The supplied local-clock timestamps do not include per-row UTC offsets. Consequently, daylight-saving-time transitions cannot be reconstructed conclusively from the CSV files alone.
8. **Weather Data Limitations:** Historical gridded weather data may not represent the exact conditions experienced at individual road sensors.
9. **Data Availability:** Hours without valid traffic readings are excluded from the traffic-weather comparison.

---

## 10. Machine Learning and Model Evaluation

This project is exclusively a descriptive data analysis study.

No machine-learning model is trained or evaluated. Therefore, predictive performance metrics, model comparisons, and baseline-model evaluations are not applicable to this project.

The analysis instead focuses on exploratory data analysis, statistical summaries, descriptive comparisons, and Spearman rank correlations.

---

## 11. Project Demonstration Video

**Demonstration video:** To be added.

The demonstration video will explain:

- The problem statement and project objectives.
- The datasets and their sources.
- Data preprocessing and methodology.
- Python implementation and analysis workflow.
- Results, visualizations, and key findings.

Video link: **[https://drive.google.com/file/d/12hxHD_BtpUqz2B3g-wuml338BIyBvDF8/view?usp=drivesdk]**

---

## 12. Final Research Paper

The research paper submitted with this project is:

[FINAL_DRAFT_PROJECT_EDS.pdf](./FINAL_DRAFT_PROJECT_EDS.pdf)

---

## 13. References

1. Open-Meteo. *Historical Weather API*. https://open-meteo.com/en/docs/historical-weather-api
2. Open-Meteo. *Historical Weather API Specification*. https://github.com/open-meteo/open-meteo/blob/main/openapi/historical-weather.yml
3. Li, Y., Yu, R., Shahabi, C., and Liu, Y. (2018). *Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting*. International Conference on Learning Representations (ICLR). https://arxiv.org/abs/1707.01926
4. Yu, B., Yin, H., and Zhu, Z. (2018). *Spatio-Temporal Graph Convolutional Networks: A Deep Learning Framework for Traffic Forecasting*. Proceedings of the Twenty-Seventh International Joint Conference on Artificial Intelligence. https://www.ijcai.org/proceedings/2018/0505.pdf
5. METR-LA traffic dataset. DCRNN research-data ecosystem. https://github.com/liyaguang/DCRNN


**Note:** The raw datasets are not included in this repository. Users must download them from the sources listed above. The notebook and demonstration video should be added when available.

##  14. Collab Link

https://colab.research.google.com/drive/1B1PRp_vGK4s0UtnpgFympq_rsDRhGA4y?usp=sharing

## 15. Video Link

https://drive.google.com/file/d/12hxHD_BtpUqz2B3g-wuml338BIyBvDF8/view?usp=drivesdk
