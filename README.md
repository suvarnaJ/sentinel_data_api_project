# SENTINEL Data Engineering & Feature Engineering Project

This project provides a runnable starter implementation for the SENTINEL assignment:
- Load CSV/CSV.GZ datasets into Pandas.
- Ingest supported entity tables into Supabase.
- Generate a data-quality report.
- Calculate time-aware transaction features using only prior records.
- Compare calculated features with the supplied feature table.
- Expose data and reports through FastAPI.
- Provide a YouTube demonstration script.

## Included source files

The following uploaded files were copied into `data/raw/`:
- `part-00021.csv`
- `part-00003(1).csv`
- `part-00001.csv`
- `part-00028(2).csv`
- `part-00018.csv.gz`
- `part-00001.csv.gz`

**Important source-data gap:** the uploaded files currently include customer, merchant, device and payment-outcome data. The transaction, label and reference-features files are not included. Therefore the project is complete as an implementation scaffold, but full feature calculations, split counts and match rates require those missing files. Do not treat empty reports or missing tables as successful validation.

## 1. Setup

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` with your Supabase project URL and service-role key (keep the key private).

## 2. Expected input files

Place files in `data/raw/`. File names can be configured through `config/dataset_map.json`.

Required logical datasets:
- customers
- merchants
- devices
- transactions
- payment_outcomes
- labels
- features (reference only; not ingested by default)

The first four uploaded dataset types are recognised by their column names. The three essential files still needed are transactions, labels and features.

## 3. Supabase schema and ingestion

Run `sql/create_table.sql` in the Supabase SQL Editor.

Then run:

```bash
python ingest.py all
```

The ingestion script reads CSV and CSV.GZ files, maps them to logical tables and upserts batches. If your actual transaction/label columns differ, update `config/dataset_map.json` and the SQL schema before ingestion.

For a local dry run without Supabase credentials:

```bash
python ingest.py all --dry-run
```

## 4. Data quality report

```bash
python scripts/quality_report.py
```

Outputs:
- `reports/data_quality_columns.csv`
- `reports/data_quality_summary.json`
- `reports/split_row_counts.csv` (when a split column exists)

Checks include null counts, duplicate rows, duplicate primary identifiers, inferred data types, numeric amount outliers (IQR flag), and split counts. IQR flags are review candidates, not automatically bad records.

## 5. Feature engineering

```bash
python scripts/feature_engineering.py
```

The feature script expects transactions with these logical fields (aliases can be added in `config/columns.json`):
- `transaction_id`, `customer_id`, `merchant_id`, `device_id`
- `transaction_time`, `amount`
- customer coordinates: `customer_latitude`, `customer_longitude`
- merchant coordinates: `merchant_latitude`, `merchant_longitude`

The supplied customer sample has `home_city` but no customer latitude/longitude. Therefore customer-merchant distance is only calculated when valid coordinates exist in the transaction/customer data. It is left null otherwise; city-centroid guesses are deliberately not made.

Feature definitions:
- `amount_to_average_ratio`: current amount divided by mean amount in the preceding 90 days.
- `is_new_device`: no prior use of the same device by that customer in the preceding 90 days.
- `customer_merchant_distance_km`: Haversine distance when both coordinate pairs exist.
- `is_night`: configurable local/UTC time window; default window is 22:00–06:00 UTC and must be confirmed against class instructions.
- `transaction_count_last_1_hour`: prior customer transactions in `(t-1h, t)`.
- `transaction_amount_last_24_hours`: prior customer transaction amount sum in `(t-24h, t)`.

All rolling windows exclude the current transaction and all future transactions. Rows are calculated in timestamp order. If the class defines different window boundaries, update the implementation and document the convention.

## 6. Reason codes / velocity / high-risk MCC

Class thresholds were not among the uploaded materials. The project intentionally does **not** invent R01–R06, velocity thresholds or high-risk MCCs.

Update `config/rules.json` using the exact class reference. The rule engine will report that configuration is incomplete until all six reason-code definitions and required thresholds are supplied.

## 7. Feature comparison

```bash
python scripts/compare_features.py
```

Compares calculated features with the reference `features` CSV by `transaction_id`, producing:
- `reports/feature_comparison.csv`
- `reports/feature_mismatches.csv`

Numeric comparisons use configurable tolerances. Missing IDs are reported separately. A mismatch is not automatically a calculation defect: inspect historical coverage, window boundaries, timezone, rounding and null semantics.

## 8. Start the API

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs

Endpoints:
- `GET /health`
- `GET /customers`
- `GET /merchants`
- `GET /devices`
- `GET /transactions`
- `GET /transactions/{transaction_id}`
- `GET /transactions/{transaction_id}/features`
- `GET /quality-report`
- `GET /feature-comparison`

The API reads local files from `DATA_DIR` for convenient demonstration. Supabase ingestion is a separate pipeline step.

## 9. Tests

```bash
pytest -q
```

## 10. YouTube presentation

Use `YOUTUBE_DEMO_SCRIPT.md`. Replace bracketed result placeholders with measured outputs after adding the missing data and running the pipeline.

## Reproducibility and limitations

- No real Supabase credentials are included.
- The uploaded files do not contain all required tables.
- Class-specific reason-code, velocity, MCC and night-window rules must be confirmed.
- Do not claim a feature match rate until the comparison script has run on the complete transaction and reference-feature data.
