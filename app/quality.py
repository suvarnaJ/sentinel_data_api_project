import pandas as pd
import numpy as np

def quality_report(datasets):
    column_rows, summary = [], {}
    for name, df in datasets.items():
        if df is None:
            summary[name] = {"status": "MISSING"}
            continue
        summary[name] = {
            "status": "LOADED", "rows": int(len(df)),
            "duplicate_rows": int(df.duplicated().sum()),
            "columns": int(len(df.columns))
        }
        for col in df.columns:
            s = df[col]
            row = {
                "dataset": name, "column": col, "dtype": str(s.dtype),
                "null_count": int(s.isna().sum()),
                "null_pct": round(float(s.isna().mean() * 100), 3),
                "distinct_count": int(s.nunique(dropna=True))
            }
            if pd.api.types.is_numeric_dtype(s):
                numeric = pd.to_numeric(s, errors="coerce").dropna()
                if len(numeric):
                    q1, q3 = numeric.quantile([.25, .75])
                    iqr = q3 - q1
                    row["iqr_outlier_count"] = int(((numeric < q1 - 1.5 * iqr) | (numeric > q3 + 1.5 * iqr)).sum())
            column_rows.append(row)
    return pd.DataFrame(column_rows), summary

def split_counts(transactions):
    for col in ["split", "data_split", "dataset_split"]:
        if col in transactions.columns:
            return transactions[col].value_counts(dropna=False).rename_axis("split").reset_index(name="row_count")
    return pd.DataFrame(columns=["split", "row_count"])
