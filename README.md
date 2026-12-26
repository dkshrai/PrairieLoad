# PrairieLoad Ontario

An interactive backtest of Ontario's daily electricity demand, using hourly data published by the Independent Electricity System Operator (IESO).

[Open the dashboard](https://dkshrai.github.io/PrairieLoad/) · [API code](api.py) · [Data build](build.py)

## Try it

Choose a month in the dashboard and inspect the heatmap, actual-versus-predicted chart and anomaly table. Select a day to see its demand, the forecast error and its peak hour. Export the selected period as CSV if you want to explore the results yourself.

To reproduce the data locally (the first build downloads the missing annual IESO files):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m unittest
python -m uvicorn api:app --port 8002
```

The dashboard runs at http://127.0.0.1:8002 and the API docs at http://127.0.0.1:8002/docs. Try `/daily?month=2` for the 29 days of February 2024. The generated HTML also works as a standalone file.

## How the backtest works

1. Read the Ontario Demand column from IESO's 2022–2024 annual hourly reports (not Market Demand).
2. Check that every hour exists once and has a positive reading. Aggregate hourly MW to daily GWh in SQLite.
3. Train standardized Ridge regression on 716 usable days in 2022–23 after a 14-day warm-up. Features include weekday, seasonal terms, demand lags (1/2/7/14) and the preceding seven-day mean.
4. Evaluate rolling daily predictions on all 366 days of 2024 against a simple seven-day lag baseline.

| 2024 mean absolute error | GWh/day |
| --- | ---: |
| Seven-day lag | 26.452 |
| Ridge | 11.020 |

The Ridge result is 58.34% lower MAE on this backtest. Six days exceeded the residual threshold of 42.887 GWh; those are model errors to investigate, not confirmed grid faults. The tests also check leap-year coverage, invalid month input, baseline consistency and aggregation totals.

Data: [2022](https://reports-public.ieso.ca/public/Demand/PUB_Demand_2022.csv), [2023](https://reports-public.ieso.ca/public/Demand/PUB_Demand_2023.csv), [2024](https://reports-public.ieso.ca/public/Demand/PUB_Demand_2024.csv). Annual CSVs are cached locally; check IESO's terms before redistributing raw data.

## Limits

This is an historical province-wide model, a standalone educational project, not affiliated with IESO or Manitoba Hydro. It does not forecast household bills or use live operational feeds. The rolling evaluation assumes the previous day is complete; reporting latency and revisions, weather, and holidays are not modelled. The January 1, 2025 API example is excluded from the reported 2024 metrics. Weather and holiday features are sensible next experiments.
