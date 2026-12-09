import json
import pandas as pd
from pathlib import Path
from app.config import DATA_DIR

ROOT = Path(__file__).resolve().parents[1]
DATASET_MAP = json.loads((ROOT / "config" / "dataset_map.json").read_text())

def read_csv_file(path):
    return pd.read_csv(path, compression="infer", low_memory=False)

def load_dataset(name):
    cfg = DATASET_MAP.get(name)
    if not cfg:
        raise KeyError(f"Unknown dataset: {name}")
    paths = []
    for pattern in cfg["files"]:
        paths.extend(DATA_DIR.glob(pattern))
    paths = sorted(set(paths))
    if not paths:
        raise FileNotFoundError(f"No file found for dataset '{name}' in {DATA_DIR}")
    frames = [read_csv_file(p) for p in paths]
    return pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]

def try_load_dataset(name):
    try:
        return load_dataset(name)
    except FileNotFoundError:
        return None
