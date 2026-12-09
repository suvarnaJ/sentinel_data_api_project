from fastapi import FastAPI, HTTPException, Query
from app.data import try_load_dataset
from app.config import REPORT_DIR
from pathlib import Path
import pandas as pd

app = FastAPI(title="SENTINEL Data API", version="1.0.0")

@app.get("/health")
def health():
    return {"status": "ok", "service": "sentinel-data-api"}

def fetch(name, limit=100, offset=0):
    df = try_load_dataset(name)
    if df is None:
        raise HTTPException(status_code=404, detail=f"Dataset '{name}' not found in DATA_DIR")
    return {"total": len(df), "limit": limit, "offset": offset,
            "data": df.iloc[offset:offset+limit].where(pd.notna(df), None).to_dict(orient="records")}

@app.get("/customers")
def customers(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
    return fetch("customers", limit, offset)

@app.get("/merchants")
def merchants(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
    return fetch("merchants", limit, offset)

@app.get("/devices")
def devices(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
    return fetch("devices", limit, offset)

@app.get("/transactions")
def transactions(limit: int = Query(100, ge=1, le=1000), offset: int = Query(0, ge=0)):
    return fetch("transactions", limit, offset)

@app.get("/transactions/{transaction_id}")
def transaction_detail(transaction_id: str):
    df = try_load_dataset("transactions")
    if df is None or "transaction_id" not in df.columns:
        raise HTTPException(status_code=404, detail="Transactions dataset or transaction_id column unavailable")
    row = df[df["transaction_id"].astype(str) == transaction_id]
    if row.empty:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return row.iloc[0].where(pd.notna(row.iloc[0]), None).to_dict()

@app.get("/transactions/{transaction_id}/features")
def transaction_features(transaction_id: str):
    p = REPORT_DIR / "calculated_features.csv"
    if not p.exists():
        raise HTTPException(status_code=404, detail="Calculated features not generated yet")
    df = pd.read_csv(p)
    row = df[df["transaction_id"].astype(str) == transaction_id]
    if row.empty:
        raise HTTPException(status_code=404, detail="Feature record not found")
    return row.iloc[0].where(pd.notna(row.iloc[0]), None).to_dict()

@app.get("/quality-report")
def quality():
    p = REPORT_DIR / "data_quality_summary.json"
    if not p.exists():
        raise HTTPException(status_code=404, detail="Run scripts/quality_report.py first")
    import json
    return json.loads(p.read_text())

@app.get("/feature-comparison")
def comparison():
    p = REPORT_DIR / "feature_comparison.csv"
    if not p.exists():
        raise HTTPException(status_code=404, detail="Run scripts/compare_features.py first")
    return pd.read_csv(p).where(pd.notna(pd.read_csv(p)), None).to_dict(orient="records")
