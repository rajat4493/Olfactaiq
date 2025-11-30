import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.loader import load_master_dataset  # noqa: E402
from engine.recommender import get_recommendations  # noqa: E402
from engine.rules import to_float  # noqa: E402

user = {
    "skin_type": "oily",
    "climate": "hot",
    "likes": ["fresh", "woody"],
    "dislikes": ["sweet"],
    "longevity_pref": "soft",
    "projection_pref": "normal",
    "anosmias": ["musk"],
}

dataset = load_master_dataset()

recs = get_recommendations(user, dataset)

for rec in recs:
    name = rec.get("name", "Unknown")
    raw_rating = (
        rec.get("rating_value")
        or rec.get("rating")
        or rec.get("score_value")
        or None
    )
    rating_val = to_float(raw_rating, default=None)

    if rating_val is not None and rating_val > 0:
        print(f">>> {name} ({rating_val:.1f}/5)")
    else:
        print(f">>> {name}")
    print(f"  score: {rec['score']:.3f}")
    accords = rec.get("accords") or []
    print(f"  accords: {', '.join(accords) if accords else 'n/a'}")
    print(f"  reason: {rec['reason']}")
    print()
