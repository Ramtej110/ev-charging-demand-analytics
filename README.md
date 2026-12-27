# EV Charging Demand Analytics and Forecasting
 
An end-to-end analytics project on simulated EV charging sessions across 12 Indian cities (January to June 2025). It cleans the raw data with Python, analyses it with SQL, measures station utilization, forecasts hourly demand with machine learning, and presents everything in a four-page Power BI dashboard.
 
**Tools:** Python (Pandas, NumPy, Scikit-learn), SQL (SQLite), Power BI
 
[Dashboard](images/overview.png)
 
## 1. Business problem
 
A charging network operator needs to decide where to add chargers, when to expect peak load and which stations are not earning their place.
 
This project answers four questions:
 
- Which cities have the highest charging demand?
- When during the day and week is demand highest?
- Which stations are underutilized?
- How accurately can hourly demand be forecast?
 
## 2. Key findings
 
| Metric | Result |
|---|---|
| Charging sessions analysed | 53,082 |
| Stations | 61 |
| Cities | 12 |
| Energy delivered | 1,089,401 kWh |
| Average energy per session | 20.52 kWh |
| Sessions in peak hours | 61.7% |
| Underutilized stations | 9 |
 
- **Demand is concentrated.** Delhi delivers the most energy (about 172.7 MWh), followed by Hyderabad and Mumbai. Bengaluru has the most sessions (11,144).
- **The evening is the busiest time.** 19:00 is the peak hour with 5,056 sessions.
- **Weekends are busier per day.** They average 322.5 sessions a day, against 281.5 on weekdays.
- **Demand is growing.** Monthly sessions rose from 8,283 in January to 9,655 in June.
- **Connector type matters.** DC connectors average about 28 kWh per session, Type 2 AC about 10 kWh.
- **Some stations lag far behind.** 9 stations are below half of their city's average utilization.
- **Forecasting gains are modest.** Random Forest is only slightly better than a simple average.
 
## 3. Dataset
 
- **Source:** simulated by `01_generate_data.py`. It does not describe real charging demand.
- **Period:** 1 January 2025 to 30 June 2025.
- **Size:** 54,456 raw rows, 53,082 after cleaning.
- **Problems added on purpose:** duplicate rows, different spellings of city names, mixed date formats, missing values and invalid energy values.
- **Main fields:** session, station, city, location, connector type, station capacity, start and end time, energy and duration.
 
## 4. Project structure
 
```
EV Charging Analysis/
├── README.md
├── requirements.txt
├── config.py                  # shared paths and dates
├── run_all.py                 # runs the whole pipeline
├── 01_generate_data.py        # creates the raw dataset
├── 02_clean_data.py           # cleans data, builds the database
├── 03_sql_queries.sql         # 8 analysis queries (Q1-Q8)
├── 03_run_sql.py              # runs the queries, saves results
├── 04_forecast_model.py       # trains and compares models
├── data/
│   ├── ev_charging_sessions_raw.csv
│   ├── ev_charging_clean.csv
│   └── ev_charging.db
├── powerbi_exports/           # CSV results and dashboard tables
├── powerbi/
│   └── EV_Charging_Dashboard.pbix
└── images/                    # dashboard screenshots
```
 
## 5. How to run it
 
Install Python 3.9 or later, then run these from the project folder:
 
```bash
pip install -r requirements.txt
python run_all.py
```
 
Or run the steps one at a time:
 
```bash
python 01_generate_data.py
python 02_clean_data.py
python 03_run_sql.py
python 04_forecast_model.py
```
 
Open `powerbi/EV_Charging_Dashboard.pbix` in Power BI Desktop. The data is stored inside the file. To refresh it, use **Transform data > Data source settings > Change Source** and point each source to your CSV files.
 
## 6. Method
 
### 6.1 Data cleaning (`02_clean_data.py`)
 
- Remove duplicate sessions.
- Standardise city and connector names.
- Read both date formats and drop rows with no start time.
- Treat energy values of 0 or less, or above 150 kWh, as missing.
- Fill missing energy with the median for that connector type.
- Add date, hour, weekday, month, weekend flag and peak period.
 
| Step | Rows remaining | Rows removed |
|---|---|---|
| Raw rows | 54,456 | - |
| Remove duplicates | 53,651 | 805 |
| Drop missing start time | 53,082 | 569 |
 
A further 387 invalid energy values were set to missing, and 1,690 missing values were filled. Neither step removes rows.
 
### 6.2 SQL analysis (`03_sql_queries.sql`)
 
Eight queries on SQLite: city summary, hourly demand, weekday against weekend, monthly demand, connector summary, underutilized stations, station rank within each city and fastest-rising stations. They use aggregation, subqueries, CTEs, a join and a window function.
 
### 6.3 Station utilization
 
Utilization = total charging minutes / total minutes in the period. A station is flagged if it is below 50% of its city's average.
 
### 6.4 Demand forecasting (`04_forecast_model.py`)
 
- **Target:** sessions per city per hour.
- **Features:** city, hour, weekday, month, weekend flag and number of stations in the city.
- **Split:** trained on January to April, tested on May and June.
 
| Model | MAE | RMSE | R² |
|---|---|---|---|
| Baseline (city-hour average) | 0.728 | 1.114 | 0.517 |
| Linear Regression | 0.922 | 1.317 | 0.325 |
| Random Forest | **0.715** | **1.081** | **0.545** |
 
### 6.5 Dashboard (Power BI)
 
**Overview**
 
![Overview](images/overview.png)
 
**Peak Demand**
 
![Peak Demand](images/peak_demand.png)
 
**Stations**
 
![Stations](images/stations.png)
 
**Forecast**
 
![Forecast](images/forecast.png)
 
## 7. Limitations and assumptions
 
- **Simulated data.** The findings show the method, not the real market.
- **Utilization is simplified.** Each station is treated as a single charging point.
- **Short history.** Six months cannot show yearly seasonality.
- **Missing factors.** Traffic, grid capacity, land cost and price are not considered.
- **Forecast accuracy.** Hourly counts per city are small and noisy.
 
## 8. What I would do next
 
- Use real charging data.
- Add recent-demand (lag) features to the forecast.
- Include traffic and location data to choose new sites.
- Add a map view to the dashboard.
 
## 9. About
 
Built by Pabolu Venkata Ram Tej as a portfolio project.
 
Contact: [LinkedIn](https://www.linkedin.com/in/pabolu-venkata-ram-tej-664bbb2a6/) | paboluramtej50@gmail.com