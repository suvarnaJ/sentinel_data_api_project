from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.data import load_dataset
from app.config import REPORT_DIR

calc = pd.read_csv(REPORT_DIR / "calculated_features.csv")
ref = load_dataset("features")
features = [
    "amount_to_average_ratio", "is_new_device", "customer_merchant_distance_km",
    "is_night", "transaction_count_last_1_hour", "transaction_amount_last_24_hours"
]
missing = [f for f in features if f not in calc.columns or f not in ref.columns]
if missing:
    raise SystemExit(f"Feature columns missing from calculated or reference data: {missing}")
m = calc[["transaction_id"] + features].merge(
    ref[["transaction_id"] + features], on="transaction_id", how="outer",
    suffixes=("_calculated", "_provided"), indicator=True
)
summary, mismatch_rows = [], []
for f in features:
    a, b = m[f + "_calculated"], m[f + "_provided"]
    if pd.api.types.is_numeric_dtype(a) or pd.api.types.is_numeric_dtype(b):
        aa, bb = pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")
        equal = np.isclose(aa, bb, rtol=1e-5, atol=1e-6, equal_nan=True)
    else:
        equal = (a.fillna("<NULL>").astype(str) == b.fillna("<NULL>").astype(str)).to_numpy()
    both = m["_merge"].eq("both").to_numpy()
    matched = int((equal & both).sum())
    compared = int(both.sum())
    summary.append({"feature": f, "matched_rows": matched, "compared_rows": compared,
                    "mismatches": compared-matched,
                    "match_rate_pct": round(100*matched/compared, 2) if compared else None})
    bad = both & ~equal
    if bad.any():
        part = m.loc[bad, ["transaction_id", f+"_calculated", f+"_provided"]].copy()
        part["feature"] = f
        mismatch_rows.append(part)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
pd.DataFrame(summary).to_csv(REPORT_DIR / "feature_comparison.csv", index=False)
pd.concat(mismatch_rows, ignore_index=True).to_csv(REPORT_DIR / "feature_mismatches.csv", index=False) if mismatch_rows else pd.DataFrame(columns=["transaction_id","calculated","provided","feature"]).to_csv(REPORT_DIR / "feature_mismatches.csv", index=False)
print(pd.DataFrame(summary).to_string(index=False))
print(f"Rows with unmatched transaction IDs: {(m['_merge'] != 'both').sum()}")
