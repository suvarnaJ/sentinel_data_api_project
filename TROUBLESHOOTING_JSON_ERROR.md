# Fix: Supabase `JSON could not be generated`

The updated `ingest.py` normalizes Pandas/NumPy values into strict JSON before sending them:
- `NaN`, `NaT`, `pd.NA`, `Infinity` become JSON `null`.
- NumPy integers/floats/booleans become native Python values.
- Pandas timestamps become ISO-8601 strings.
- Nested dictionaries/lists are normalized recursively.
- Uploads default to batches of 200 and print the exact failing table/batch.

From the project root, run:

```powershell
python ingest.py all --dry-run
python ingest.py all --batch-size 100
```

If the upload still fails, use the printed table name, columns, batch range and preview to identify the failing record. Compare those CSV columns with `sql/create_table.sql`. Do not paste your Supabase service-role key into chat or commit `.env`.
