import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def load_json(path):
    path = Path(path)
    if not path.is_absolute():
        path = DATA_DIR / path

    with open(path, "r") as f:
        return json.load(f)


def load_master_dataset():
    data = load_json("master_dataset.json")

    if isinstance(data, dict) and "perfumes" in data:
        return data["perfumes"]

    return data


def load_biology_rules():
    for candidate in ("biology.json", "olfactiq_biology.json"):
        candidate_path = DATA_DIR / candidate
        if candidate_path.exists():
            return load_json(candidate_path)

    raise FileNotFoundError("No biology rules file found in data/")

