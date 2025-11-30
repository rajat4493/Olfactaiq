import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MASTER_PATH = ROOT / "data" / "master_dataset.json"

def main():
    data = json.loads(MASTER_PATH.read_text(encoding="utf-8"))
    perfumes = data.get("perfumes", [])
    if not perfumes:
        print("No perfumes found in master_dataset.json")
        return

    df = pd.DataFrame(perfumes)
    cols = [c for c in ["name", "brand", "score"] if c in df.columns]
    print(df.sort_values("score", ascending=False)[cols].head(5))
    
if __name__ == "__main__":
    main()
