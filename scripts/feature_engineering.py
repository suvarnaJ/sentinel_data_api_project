from pathlib import Path
import json, sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.data import load_dataset
from app.features import calculate_features
from app.config import REPORT_DIR

tx = load_dataset("transactions")
rules = json.loads((Path(__file__).resolve().parents[1] / "config" / "rules.json").read_text())
night = rules.get("night_window_utc", {})
result = calculate_features(tx, night.get("start_hour", 22), night.get("end_hour", 6))
REPORT_DIR.mkdir(parents=True, exist_ok=True)
result.to_csv(REPORT_DIR / "calculated_features.csv", index=False)
print(f"Saved {len(result)} feature rows to {REPORT_DIR / 'calculated_features.csv'}")
