# PrairieLoad Ontario
Historical demand forecasting using IESO's Ontario Demand column, excluding the separate Market Demand series. Independent project, no affiliation with IESO or Manitoba Hydro. This is a province, not a household. No retail bill is estimated.

## Quick start
Open PrairieLoad-Ontario.html directly, or use your existing PrairieLoad Python environment. In the extracted Ontario folder:
```
python build.py
python -m unittest
python -m uvicorn api:app --port 8002
```
Open http://127.0.0.1:8002 and /docs. The server serves the rebuilt snapshot. /daily?month=2 returns 29 days. /forecast is a historical prediction for Jan 1, 2025, not a live feed.
For a fresh environment use python3 -m venv .venv then source .venv/bin/activate and python -m pip install -r requirements.txt. The build was tested on Python 3.12 with pandas 2.2.3. Requirements use pandas 2.3.3 for Python 3.14.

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
