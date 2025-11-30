import math

from .rules import (
    anosmia_penalty,
    climate_avoid_penalty,
    climate_prefer_score,
    longevity_fit,
    normalize_accords,
    popularity_score,
    projection_fit,
    skin_amplification_penalty,
    to_float,
    vibe_match,
)


def compute_score(user_profile, perfume):
    """Compute composite score blending biology, climate, vibe, and quality."""
    accords = normalize_accords(perfume.get("accords"))
    perfume_view = dict(perfume)
    perfume_view["accords"] = accords

    amp = skin_amplification_penalty(user_profile, perfume_view)
    cl_pref = climate_prefer_score(user_profile, perfume_view)
    cl_avoid = climate_avoid_penalty(user_profile, perfume_view)
    ano = anosmia_penalty(user_profile, perfume_view)
    long_fit = longevity_fit(user_profile, perfume_view)
    proj_fit = projection_fit(user_profile, perfume_view)
    vibe = vibe_match(user_profile, perfume_view)
    popularity = popularity_score(perfume_view)

    raw_rating = (
        perfume_view.get("rating")
        or perfume_view.get("rating_value")
        or perfume_view.get("Rating Value")
        or perfume_view.get("score")
        or 4.0
    )
    base_quality = to_float(raw_rating, default=4.0) / 5.0
    base_quality = max(0.0, min(base_quality, 1.0))

    score = (
        1.2 * amp +
        1.5 * cl_pref +
        1.2 * cl_avoid +
        1.8 * ano +
        0.8 * long_fit +
        0.7 * proj_fit +
        0.9 * vibe +
        0.5 * base_quality +
        0.4 * popularity
    )

    if math.isnan(score) or math.isinf(score):
        return 0.0

    return float(score)

