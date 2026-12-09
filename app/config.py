import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data" / "raw"))
REPORT_DIR = Path(os.getenv("REPORT_DIR", ROOT / "reports"))
