"""Backtest a daily Ontario energy forecast using historical IESO hourly MW."""
import sqlite3
from urllib.request import urlopen
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error

ROOT = Path(__file__).resolve().parent
SOURCE = 'https://reports-public.ieso.ca/public/Demand/PUB_Demand_{}.csv'

def load(year):
    path = ROOT / f'{year}.csv'
    if not path.exists():
        with urlopen(SOURCE.format(year), timeout=45) as response:
            content = response.read()
        if b'Ontario Demand' not in content:
            raise ValueError('Missing Ontario Demand column')
        path.write_bytes(content)
    df = pd.read_csv(path,skiprows=3)[['Date','Hour','Ontario Demand']]
    df.columns = ['day','hour','mw']
    days = pd.date_range(f'{year}-01-01',f'{year}-12-31').strftime('%Y-%m-%d')
    expected = pd.MultiIndex.from_product([days,range(1,25)])
    actual = pd.MultiIndex.from_frame(df[['day','hour']])
    if len(df)!=len(expected) or not actual.is_unique or len(expected.difference(actual)):
        raise ValueError(f'Incomplete or duplicate hourly data for {year}')
    if not (np.isfinite(df.mw) & (df.mw>0)).all():
        raise ValueError('Invalid MW reading')
    return df

def main():
    raw = pd.concat([load(y) for y in (2022,2023,2024)],ignore_index=True)
    with sqlite3.connect(ROOT/'meter.db') as db:
        raw.to_sql('meter',db,index=False,if_exists='replace')
        d = pd.read_sql_query((ROOT/'daily.sql').read_text(),db)
    d.loc[len(d),'day']='2025-01-01'
    dates = pd.to_datetime(d.day)
    features = pd.get_dummies(dates.dt.dayofweek,prefix='weekday',dtype=float)
    for lag in [1,2,7,14]:
        features[f'lag{lag}']=d.gwh.shift(lag)
    features['mean7']=d.gwh.shift(1).rolling(7).mean()
    for i in (1,2):
        phase = i*2*np.pi*dates.dt.dayofyear/365.25
        features[f'sin{i}']=np.sin(phase)
        features[f'cos{i}']=np.cos(phase)
    train=(dates.dt.year<2024)&features.notna().all(axis=1)
    model=make_pipeline(StandardScaler(),Ridge(alpha=2))
    model.fit(features[train],d.gwh[train])
    valid=features.notna().all(axis=1)
    d.loc[valid,'forecast']=model.predict(features[valid]).round(3)
    d['baseline']=d.gwh.shift(7)
    d['residual']=(d.gwh-d.forecast).round(3)
    threshold=round(3*d.loc[train,'residual'].std(),3)
    d['flag']=(d.residual.abs()>threshold).astype(int)
    report=d[dates.dt.year>=2024]
    test=report.iloc[:-1]
    print('Hourly observations:',len(raw),'Training days:',train.sum(),'Test days:',len(test))
    for col in ['forecast','baseline']:
        print(col,'MAE (GWh/day):',mean_absolute_error(test.gwh,test[col]))
    print('Threshold:',threshold,'Flagged days:',test.flag.sum())
    print(test.loc[test.peak_mw.idxmax()])
    test.to_csv(ROOT/'daily.csv',index=False)
    with sqlite3.connect(ROOT/'meter.db') as db:
        report.to_sql('daily',db,index=False,if_exists='replace')
    page=(ROOT/'template.html').read_text().replace('CUTOFF_VALUE',str(threshold))
    (ROOT/'PrairieLoad-Ontario.html').write_text(page.replace('REPORT_DATA',report.to_json(orient='records')))
if __name__=='__main__':
    main()
