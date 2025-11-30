from .rules import get_accords, normalize_accords, to_float
from .scoring import compute_score


def get_recommendations(user_profile, master_dataset, top_n=3):
    perfumes = master_dataset
    if isinstance(master_dataset, dict) and "perfumes" in master_dataset:
        perfumes = master_dataset["perfumes"]

    results = []

    for perfume in perfumes:
        score = compute_score(user_profile, perfume)
        results.append((perfume, score))

    results.sort(key=lambda x: x[1], reverse=True)
    top = results[:top_n]

    final = []
    for perfume, score in top:
        reason = build_reason(perfume, user_profile)
        final.append({
            "name": perfume.get("name") or perfume.get("\ufeffPerfume"),
            "brand": perfume.get("brand"),
            "accords": get_accords(perfume),
            "score": score,
            "reason": reason,
        })

    return final


def build_reason(perfume, user_profile):
    parts = []

    accords = normalize_accords(perfume.get("accords")) or get_accords(perfume)
    accord_set = set(accords)

    likes = {item.lower().strip() for item in user_profile.get("likes", []) if item}
    dislikes = {item.lower().strip() for item in user_profile.get("dislikes", []) if item}

    like_hits = [a for a in accords if a in likes]
    if like_hits:
        parts.append(f"Spotlights your love for {', '.join(like_hits[:2])} nuances.")
    elif accords:
        parts.append(f"Leans into {', '.join(accords[:2])} tones for daily wear.")

    if dislikes:
        dislike_hits = [a for a in accords if a in dislikes]
        if dislike_hits:
            parts.append(f"Softens the {dislike_hits[0]} facet so it never overwhelms you.")
        else:
            parts.append("Steers clear of the accords you usually skip.")

    climate = (user_profile.get("climate") or "").lower()
    fresh_set = {"fresh", "citrus", "green", "aquatic", "aromatic"}
    heavy_set = {"gourmand", "sweet", "amber", "oud"}
    warm_set = {"amber", "woody", "spicy", "oriental"}

    if climate in {"hot", "hot_humid", "hot_dry"}:
        if fresh_set & accord_set:
            parts.append("Ideal for hot weather thanks to its breezy, airy character.")
        elif heavy_set & accord_set:
            parts.append("Richer accords mean it shines on warm nights or cooler indoor spaces.")
    elif climate in {"cold", "cold_dry"} and warm_set & accord_set:
        parts.append("Perfect for cold snaps with its warm, cozy backbone.")

    skin = (user_profile.get("skin_type") or "").lower()
    if skin == "oily" and "sweet" not in accord_set:
        parts.append("Keeps sweetness in check so it feels clean on oilier skin.")
    elif skin == "dry" and accord_set:
        parts.append("Has enough density to cling nicely to drier skin.")

    longevity_note = _describe_performance(
        user_profile.get("longevity_pref"),
        perfume.get("longevity") or perfume.get("performance") or perfume.get("strength"),
        label="longevity",
    )
    if longevity_note:
        parts.append(longevity_note)

    projection_note = _describe_performance(
        user_profile.get("projection_pref"),
        perfume.get("sillage") or perfume.get("projection") or perfume.get("strength"),
        label="projection",
    )
    if projection_note:
        parts.append(projection_note)

    rating_val = (
        perfume.get("rating_value")
        or perfume.get("Rating Value")
        or perfume.get("rating")
    )
    rating = to_float(rating_val, default=0.0)
    votes = to_float(
        perfume.get("rating_count") or perfume.get("Rating Count") or perfume.get("votes"),
        default=0.0,
    )
    if rating >= 4.2 and votes >= 50:
        parts.append(f"Community favorite ({rating:.1f}★ from {int(votes):,} votes).")
    elif rating and votes == 0:
        parts.append("Still under the radar, so it feels more personal.")

    return " ".join(parts) if parts else "A balanced match for your profile."


def _describe_performance(user_pref, perfume_value, label="longevity"):
    """Turn longevity/projection matching into a short phrase."""
    if not user_pref or not perfume_value:
        return ""

    pref = user_pref.lower()
    value = str(perfume_value).lower()

    strong_tokens = {"beast", "heavy", "eternal", "long"}
    soft_tokens = {"soft", "intimate", "weak"}

    if pref in {"beast", "strong"}:
        if any(token in value for token in strong_tokens):
            return f"Delivers the bold {label} you asked for."
    elif pref == "soft":
        if any(token in value for token in soft_tokens) or "moderate" in value:
            return f"Stays close to skin so {label} never shouts."
    else:
        if "moderate" in value:
            return f"Balanced {label} keeps it versatile."
    return ""
