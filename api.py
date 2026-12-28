from pathlib import Path
import sqlite3
from contextlib import closing
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

root = Path(__file__).resolve().parent
app = FastAPI(title="PrairieLoad Ontario IESO backtest")
@app.get("/")
def dashboard():
    return FileResponse(root/"PrairieLoad-Ontario.html")

def query(sql, params=()):
    with closing(sqlite3.connect(root/"meter.db")) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute(sql,params)]

@app.get("/daily")
def daily(month:int=Query(None,ge=1,le=12)):
    prefix = f"2024-{month:02d}" if month else "2024"
    return query("SELECT * FROM daily WHERE day LIKE ? ORDER BY day",(prefix+"%",))

@app.get("/forecast")
def forecast():
    rows = query("SELECT day, forecast, baseline FROM daily WHERE gwh IS NULL ORDER BY day LIMIT 1")
    if not rows:
        raise HTTPException(status_code=404, detail="Forecast not available")
    return rows[0]
