# SENTINEL YouTube Demonstration Script (8–10 minutes)

## 1. Introduction (0:00–0:45)
Hello everyone. In this video, I will demonstrate my SENTINEL data engineering and feature engineering work. I will cover dataset ingestion, Supabase integration, FastAPI endpoints, data quality checks, time-aware feature calculations and comparison against the supplied feature reference.

## 2. Dataset and ingestion (0:45–2:00)
I reviewed the customer, merchant, device, transaction, payment-outcome and label datasets. I used Pandas for inspection and Supabase PostgreSQL for persistence. I created the database tables using the SQL schema and loaded records in batches using `python ingest.py all`. I will show the ingestion output and verify the row counts.

## 3. API demonstration (2:00–3:00)
I built REST endpoints using FastAPI. I will open `/docs`, run the health check and retrieve sample customers, merchants, devices and transactions. The API also exposes transaction features and generated quality/comparison reports.

## 4. Data quality (3:00–4:15)
I checked null values per column, duplicate records, data types, numeric amount outliers and row counts per warmup, train, validation and holdout split. I reviewed nulls in context: for example, a failure code may be legitimately null for successful payments. The generated CSV reports provide the detailed results.

## 5. Feature engineering and leakage prevention (4:15–6:30)
I independently calculated six features: amount-to-90-day-average ratio, new-device flag, customer-to-merchant distance using Haversine, night-time flag, previous one-hour transaction count and previous 24-hour transaction amount. Every historical feature uses records strictly before the current transaction. The current transaction and all future records are excluded. I used UTC timestamps and documented the window boundaries. Distance remains unavailable if coordinate pairs are missing rather than inventing coordinates from city names.

## 6. Reason codes and comparison (6:30–8:15)
I implemented a configurable rule-engine entry point for R01–R06, velocity and high-risk MCC rules. The exact class thresholds must be entered in the configuration; I have not guessed them. I compared each calculated feature with the supplied feature table by transaction ID and generated match percentages and a transaction-level mismatch file. I will show the actual measured percentages and explain mismatches based on historical coverage, timezone, boundaries, rounding and null semantics.

## 7. Conclusion (8:15–9:00)
This demonstrates the data foundation needed by a real-time fraud detection system. Reliable ingestion, data quality, leakage-free features and explainable validation are essential before model training or real-time decisioning. Thank you.

## Presenter checklist
- Replace all generic statements with actual measured row counts and percentages.
- Show Swagger `/docs`.
- Show the quality summary and split counts.
- Show at least one feature calculation with its historical records.
- Show the feature comparison and one investigated mismatch.
- Do not claim complete results while transaction, label or reference-feature files or class thresholds are missing.
