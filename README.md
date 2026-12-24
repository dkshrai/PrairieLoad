# PrairieLoad Ontario

**[Live demo · Explore Ontario electricity demand](https://dkshrai.github.io/PrairieLoad/)**

Historical demand forecasting using IESO's Ontario Demand column, excluding the separate Market Demand series. Independent project, no affiliation with IESO or Manitoba Hydro. This is a province, not a household. No retail bill is estimated.

## Dashboard

Explore all 366 days of 2024 or select a month to update the summary cards, charts, model comparison and anomaly list.

- **Daily demand heatmap** — Hover over a day to see actual and predicted energy in GWh. Select it to inspect the forecast error, previous week's demand and peak hour. The colour scale stays fixed across months.
- **Actual vs. predicted demand** — Compare daily readings with Ridge predictions. Orange markers identify anomalies. Focus the chart and use the arrow keys to browse days, then press Enter for details.
- **Model comparison** — Compare mean absolute error (MAE) in GWh/day against a baseline that repeats demand from seven days earlier. Lower values indicate smaller errors.
- **Anomaly investigation** — Select a date in the table to see how far the absolute error exceeded 42.887 GWh and which estimate was closer. A positive gap means actual demand exceeded the prediction.
- **CSV export** — Choose **Export CSV** to download the selected period with daily demand, peak MW, peak hour, both estimates, residuals and anomaly flags.

## Quick start

From the project directory, activate your Python environment. To create a new one on macOS or Linux, run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Build the dashboard and run the tests. The first build downloads any missing IESO reports.

```sh
python build.py
python -m unittest
```

Open the generated `PrairieLoad-Ontario.html` directly, or start the local server with `python -m uvicorn api:app --port 8002`.

Visit the [dashboard](http://127.0.0.1:8002) or [API documentation](http://127.0.0.1:8002/docs). The endpoint `/daily?month=2` returns 29 days. The historical prediction for January 1, 2025 at `/forecast` is excluded from the dashboard metrics and CSV exports.

## Source and method
https://reports-public.ieso.ca/public/Demand/PUB_Demand_2022.csv
https://reports-public.ieso.ca/public/Demand/PUB_Demand_2023.csv
https://reports-public.ieso.ca/public/Demand/PUB_Demand_2024.csv

Annual reports cached as YEAR.csv. Remove cached CSVs to fetch again. Check IESO terms before redistributing source files. For a public code repository omit raw files and generated outputs using the included .gitignore.
SQL sums hourly MW times one hour into daily MWh, then divides by 1,000 for GWh. Hour labels are 1–24. Full-year validation requires exactly one positive reading per hour.
Standardized ridge regression on 716 usable days in 2022–23 after a 14-day warm-up. Features include weekday, seasonal harmonics, lags 1/2/7/14 and the previous seven-day average. Compare against a seven-day lag. Each rolling prediction assumes the previous day is complete. Actual reporting latency and revisions are not modelled. No weather or holidays. Historical results are specific to this dataset.
2024 MAE 11.020 vs 26.452 GWh/day, 58.34% lower. Six absolute residuals exceeded three training residual standard deviations (42.887 GWh). Do not interpret as confirmed grid faults.
## Try it
Import daily.csv into Power BI. Use day as Date, plot gwh and forecast, sort by absolute residual. Compare the highest peak day with the worst forecast day. Explain why different dates can appear.
