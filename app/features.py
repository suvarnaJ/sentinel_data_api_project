import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
ALIASES = json.loads((ROOT / "config" / "columns.json").read_text())

def resolve_columns(df):
    mapping = {}
    for logical, candidates in ALIASES.items():
        for candidate in candidates:
            if candidate in df.columns:
                mapping[logical] = candidate
                break
    return mapping

def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = [np.radians(pd.to_numeric(x, errors="coerce")) for x in (lat1, lon1, lat2, lon2)]
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 6371.0088 * 2 * np.arcsin(np.sqrt(a.clip(0, 1)))

def calculate_features(transactions, night_start=22, night_end=6):
    df = transactions.copy()
    c = resolve_columns(df)
    required = ["transaction_id", "customer_id", "device_id", "transaction_time", "amount"]
    missing = [x for x in required if x not in c]
    if missing:
        raise ValueError(f"Transactions missing required logical columns: {missing}. Available columns: {list(df.columns)}")

    rename = {actual: logical for logical, actual in c.items()}
    df = df.rename(columns=rename)
    df["transaction_time"] = pd.to_datetime(df["transaction_time"], utc=True, errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    if df["transaction_time"].isna().any():
        raise ValueError("Some transaction_time values could not be parsed; correct them before feature engineering.")

    df = df.sort_values(["customer_id", "transaction_time", "transaction_id"]).reset_index(drop=True)
    out = []
    for customer_id, group in df.groupby("customer_id", sort=False):
        group = group.sort_values(["transaction_time", "transaction_id"]).copy()
        times = group["transaction_time"]
        amounts = group["amount"]
        devices = group["device_id"].astype("string")
        ratio, new_device, count_1h, amount_24h = [], [], [], []
        prior_times, prior_amounts, prior_devices = [], [], []
        for i, row in group.iterrows():
            t = row["transaction_time"]
            lower90 = t - pd.Timedelta(days=90)
            lower1h = t - pd.Timedelta(hours=1)
            lower24h = t - pd.Timedelta(hours=24)
            # Strictly prior records only; equal timestamps are excluded as well.
            mask90 = (times < t) & (times > lower90)
            mask1h = (times < t) & (times > lower1h)
            mask24 = (times < t) & (times > lower24h)
            hist_avg = amounts[mask90].mean()
            ratio.append(row["amount"] / hist_avg if pd.notna(hist_avg) and hist_avg != 0 else np.nan)
            seen = devices[(times < t) & (times > lower90)]
            new_device.append(int(row["device_id"] not in set(seen.dropna())))
            count_1h.append(int(mask1h.sum()))
            amount_24h.append(float(amounts[mask24].sum(min_count=1)) if mask24.any() else 0.0)

        group["amount_to_average_ratio"] = ratio
        group["is_new_device"] = new_device
        group["transaction_count_last_1_hour"] = count_1h
        group["transaction_amount_last_24_hours"] = amount_24h
        hour = group["transaction_time"].dt.hour
        group["is_night"] = ((hour >= night_start) | (hour < night_end)).astype("int8") if night_start > night_end else ((hour >= night_start) & (hour < night_end)).astype("int8")

        if all(x in group.columns for x in ["customer_latitude", "customer_longitude", "merchant_latitude", "merchant_longitude"]):
            group["customer_merchant_distance_km"] = haversine_km(
                group["customer_latitude"], group["customer_longitude"],
                group["merchant_latitude"], group["merchant_longitude"]
            )
        else:
            group["customer_merchant_distance_km"] = np.nan
        out.append(group)

    result = pd.concat(out, ignore_index=True) if out else df
    return result.sort_values("transaction_time").reset_index(drop=True)

def apply_reason_codes(features, rules_path=None):
    rules_path = Path(rules_path or ROOT / "config" / "rules.json")
    rules = json.loads(rules_path.read_text())
    missing = [k for k, v in rules.get("reason_codes", {}).items() if v is None]
    if missing:
        features = features.copy()
        features["reason_codes"] = [[] for _ in range(len(features))]
        features["rules_configuration_status"] = "INCOMPLETE: populate exact class thresholds for " + ", ".join(missing)
        return features
    # Rule expressions are intentionally not interpreted as arbitrary Python.
    # Implement explicit, reviewed predicates once the class rules are supplied.
    features = features.copy()
    features["reason_codes"] = [[] for _ in range(len(features))]
    features["rules_configuration_status"] = "CONFIGURED BUT PREDICATES REQUIRE IMPLEMENTATION"
    return features
