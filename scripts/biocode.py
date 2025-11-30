import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # go 1 level up from /scripts
BIO_PATH = ROOT / "data" / "olfactiq_biology.json"

def load_biology_kb():
    with BIO_PATH.open(encoding="utf-8") as f:
        return json.load(f)