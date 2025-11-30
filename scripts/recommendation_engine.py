from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import Dict, List

import pandas as pd

NOTE_COLUMNS = ["notes", "top_notes", "heart_notes", "base_notes"]


def aggregate_notes(profile: Dict[str, str], biology: Dict[str, Dict]) -> Dict[str, int]:
    """Build note weights from the biology KB and the active profile."""
    weights: Counter = Counter()
    skin_type = profile.get("skin_type")
    climate = profile.get("climate")

    skin_data = biology.get("skin_types", {}).get(skin_type, {})
    climate_data = biology.get("climates", {}).get(climate, {})

    _bump(weights, skin_data.get("amplifies"), 2)
    _bump(weights, skin_data.get("weakens"), -1)
    _bump(weights, climate_data.get("prefer"), 2)
    _bump(weights, climate_data.get("avoid"), -2)
    _bump(weights, profile.get("anosmias"), -3)

    return dict(weights)


def score_perfume(row: pd.Series, weights: Dict[str, int]) -> float:
    """Score a perfume row using the aggregated weights."""
    print("DEBUG NOTES:", row.get("name"), row.get("notes"))

    score = 0.0
    for column in NOTE_COLUMNS:
        if column not in row:
            continue
        notes = row[column] or []
        for note in _ensure_iterable(notes):
            score += weights.get(note.lower(), 0)
    return score


def _bump(counter: Counter, items: Iterable[str] | None, delta: int) -> None:
    if not items:
        return
    for item in items:
        counter[item.lower()] += delta


def _ensure_iterable(value: object) -> List[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Iterable):
        return [str(v) for v in value if str(v).strip()]
    return []
