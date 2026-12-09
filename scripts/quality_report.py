from pathlib import Path
import json, sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.data import try_load_dataset
from app.quality import quality_report, split_counts
from app.config import REPORT_DIR

names = ["customers", "merchants", "devices", "transactions", "payment_outcomes", "labels"]
datasets = {n: try_load_dataset(n) for n in names}
columns, summary = quality_report(datasets)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
columns.to_csv(REPORT_DIR / "data_quality_columns.csv", index=False)
(REPORT_DIR / "data_quality_summary.json").write_text(json.dumps(summary, indent=2))
tx = datasets.get("transactions")
if tx is not None:
    split_counts(tx).to_csv(REPORT_DIR / "split_row_counts.csv", index=False)
print(json.dumps(summary, indent=2))
