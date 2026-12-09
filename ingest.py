import argparse
import json
import math
import os
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from dotenv import load_dotenv
from supabase import create_client

from app.config import DATA_DIR
from app.data import read_csv_file

ROOT = Path(__file__).resolve().parent
MAP = json.loads((ROOT / "config" / "dataset_map.json").read_text(encoding="utf-8"))


def collect(name):
    cfg = MAP[name]
    paths = []
    for pattern in cfg["files"]:
        paths.extend(DATA_DIR.glob(pattern))
    paths = sorted(set(paths))
    if not paths:
        return None
    return pd.concat([read_csv_file(path) for path in paths], ignore_index=True)


def json_safe(value):
    """Convert Pandas/NumPy values recursively to strict JSON-compatible values."""
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(v) for v in value]
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    try:
        missing = pd.isna(value)
        if isinstance(missing, (bool, np.bool_)) and missing:
            return None
    except (TypeError, ValueError):
        pass
    if isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def dataframe_to_records(df):
    raw_records = df.to_dict(orient="records")
    records = [json_safe(record) for record in raw_records]
    return json.loads(json.dumps(records, allow_nan=False, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="Load SENTINEL CSV/CSV.GZ files into Supabase.")
    parser.add_argument("target", choices=["all", *MAP.keys()])
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--batch-size", type=int, default=200)
    args = parser.parse_args()
    if args.batch_size < 1:
        parser.error("--batch-size must be at least 1")

    load_dotenv()
    client = None
    if not args.dry_run:
        url, key = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise SystemExit("Set SUPABASE_URL and SUPABASE_KEY in .env, or run with --dry-run.")
        client = create_client(url, key)

    names = list(MAP) if args.target == "all" else [args.target]
    for name in names:
        df = collect(name)
        if df is None:
            print(f"SKIP {name}: no matching CSV found in {DATA_DIR}")
            continue
        print(f"\n{name}: {len(df)} rows, {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)}")
        records = dataframe_to_records(df)
        if args.dry_run:
            print(f"DRY RUN OK: {len(records)} JSON-safe records prepared for table '{name}'")
            continue
        for start in range(0, len(records), args.batch_size):
            batch = records[start:start + args.batch_size]
            end = start + len(batch)
            try:
                client.table(name).upsert(batch).execute()
                print(f"Uploaded {name}: rows {start + 1}-{end} of {len(records)}")
            except Exception as exc:
                preview = json.dumps(batch[0], ensure_ascii=False)[:1200] if batch else "EMPTY"
                print(f"\nUPLOAD FAILED\nTable: {name}\nCSV rows in batch: {start + 1}-{end}\nBatch size: {len(batch)}\nFirst record preview: {preview}\nError: {exc}\nCheck CSV columns against sql/create_table.sql and confirm PostgreSQL column types.")
                raise


if __name__ == "__main__":
    main()
