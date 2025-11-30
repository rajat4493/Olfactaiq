import json
from pathlib import Path

from biocode import load_biology_kb
from perfume_master import load_and_merge_perfume_csvs
from recommendation_engine import aggregate_notes, score_perfume

ROOT_DIR = Path(__file__).resolve().parent.parent
MASTER_DATASET_PATH = ROOT_DIR / "data" / "master_dataset.json"

PROFILE = {
    "skin_type": "oily",
    "climate": "hot_humid",
    "anosmias": ["musk"],
    "diet_flags": [],
}


def main() -> None:
    biology = load_biology_kb()
    perfumes = load_and_merge_perfume_csvs()
    weights = aggregate_notes(PROFILE, biology)

    perfumes["score"] = perfumes.apply(lambda row: score_perfume(row, weights), axis=1)
    perfumes = perfumes.sort_values("score", ascending=False).reset_index(drop=True)

    master_payload = {
        "profile": PROFILE,
        "biology_kb": biology,
        "perfumes": perfumes.to_dict(orient="records"),
    }
    MASTER_DATASET_PATH.write_text(
        json.dumps(master_payload, indent=2), encoding="utf-8"
    )

    score_columns = [col for col in ("name", "brand", "score") if col in perfumes.columns]
    if score_columns:
        print("Top 5 Perfumes")
        print(perfumes.head(5)[score_columns])
    print(f"Saved merged master dataset to {MASTER_DATASET_PATH}")


if __name__ == "__main__":
    main()
