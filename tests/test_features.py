import pandas as pd
from app.features import calculate_features, haversine_km

def test_historical_windows_exclude_current_and_future():
    df = pd.DataFrame([
        {"transaction_id":"t1","customer_id":"c1","device_id":"d1","transaction_time":"2025-01-01T09:30:00Z","amount":10},
        {"transaction_id":"t2","customer_id":"c1","device_id":"d1","transaction_time":"2025-01-01T09:45:00Z","amount":20},
        {"transaction_id":"t3","customer_id":"c1","device_id":"d2","transaction_time":"2025-01-01T10:00:00Z","amount":30},
    ])
    out = calculate_features(df)
    r = out[out.transaction_id == "t3"].iloc[0]
    assert r["transaction_count_last_1_hour"] == 2
    assert r["transaction_amount_last_24_hours"] == 30
    assert r["amount_to_average_ratio"] == 2
    assert r["is_new_device"] == 1

def test_haversine_same_point_is_zero():
    d = haversine_km(pd.Series([19.0]), pd.Series([72.0]), pd.Series([19.0]), pd.Series([72.0]))
    assert abs(float(d.iloc[0])) < 1e-9
