import pandas as pd
from pathlib import Path
import json


ROOT_DIR = Path(__file__).resolve().parent.parent
MASTER_DATASET_PATH = ROOT_DIR / "data"

files = [
    "final_perfume_data.csv",
    "fra_perfumes.csv",
    "fra_cleaned.csv",
    "rashkilperfume.csv",
]

for f in files:
    try:
        df = pd.read_csv(Path(MASTER_DATASET_PATH) / f)
        print("\n=== ", f, "===")
        print(df.columns.tolist())
        print(df.head(3))
    except Exception as e:
        print(f"Error reading {f}: {e}")
