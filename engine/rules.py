import ast
import math
from typing import Iterable, List


ACCORD_KEYS = [
    "mainaccord1",
    "mainaccord2",
    "mainaccord3",
    "mainaccord4",
    "mainaccord5",
]

BAD_ACCORD_TOKENS = {"nan", "none", "null", ""}


def to_float(value, default=0.0):
    """
    Safely convert arbitrary inputs to float.
    Handles None, numbers, EU decimals, and string NaNs.
    """
    if value is None:
        return default

    if isinstance(value, (int, float)):
        value = float(value)
        if math.isnan(value) or math.isinf(value):
            return default
        return value

    if isinstance(value, str):
        cleaned = value.strip().replace(",", ".")
        if cleaned.lower() in BAD_ACCORD_TOKENS:
            return default
        try:
            value = float(cleaned)
        except ValueError:
            return default
        if math.isnan(value) or math.isinf(value):
            return default
        return value

    return default


def normalize_accords(value) -> List[str]:
    """
    Normalize an accord field to a clean, lowercase list.
    """
    if value is None:
        return []

    if isinstance(value, list):
        items = value
    elif isinstance(value, str):
        text = value.strip()
        if not text:
            items = []
        elif text.startswith("[") and text.endswith("]"):
            try:
                parsed = ast.literal_eval(text)
                items = parsed if isinstance(parsed, Iterable) else [parsed]
            except Exception:
                items = [text]
        else:
            items = [text]
    elif isinstance(value, Iterable):
        items = list(value)
    else:
        items = [value]

    cleaned = []
    seen = set()
    for item in items:
        if item is None:
            continue
        token = str(item).strip()
        lowered = token.lower()
        if not token or lowered in BAD_ACCORD_TOKENS:
            continue
        if lowered not in seen:
            seen.add(lowered)
            cleaned.append(lowered)
    return cleaned


def get_accords(perfume) -> List[str]:
    accords = normalize_accords(perfume.get("accords"))
    if accords:
        return accords

    accords = normalize_accords(perfume.get("Main Accords"))
    if accords:
        return accords

    buffer: List[str] = []
    for key in ACCORD_KEYS:
        buffer.extend(normalize_accords(perfume.get(key)))
    if buffer:
        return normalize_accords(buffer)

    if perfume.get("notes"):
        return normalize_accords(perfume["notes"])

    return []


def skin_amplification_penalty(user_profile, perfume) -> float:
    """
    Estimate how skin chemistry amplifies or dampens accords.
    """
    skin = (user_profile.get("skin_type") or "normal").lower()
    accords = set(get_accords(perfume))
    penalty = 0.0

    heavy = {"gourmand", "sweet", "amber", "oud", "resinous"}
    rich = {"amber", "woody", "resinous", "oriental", "smoky"}

    if skin == "oily":
        if accords & heavy:
            penalty -= 0.3
    elif skin == "dry":
        if accords & rich:
            penalty += 0.2
        if {"fresh", "citrus"} & accords:
            penalty -= 0.05

    return penalty


def climate_prefer_score(user_profile, perfume) -> float:
    """
    Positive reinforcement for accords that thrive in the user's climate.
    """
    climate = (user_profile.get("climate") or "temperate").lower()
    accords = set(get_accords(perfume))

    hot_climates = {"hot", "hot_humid", "hot_dry"}
    cold_climates = {"cold", "cold_dry"}

    score = 0.0
    if climate in hot_climates:
        pref = {"fresh", "citrus", "green", "aquatic", "aromatic"}
        hits = len(pref & accords)
        if hits:
            score += 0.3 + 0.1 * (hits - 1)
    elif climate in cold_climates:
        pref = {"amber", "spicy", "woody", "oriental", "smoky"}
        hits = len(pref & accords)
        if hits:
            score += 0.35 + 0.1 * (hits - 1)
    else:
        pref = {"woody", "fresh", "citrus"}
        hits = len(pref & accords)
        if hits:
            score += 0.1 * hits

    return max(score, 0.0)


def climate_avoid_penalty(user_profile, perfume) -> float:
    """
    Penalize accords that fight against climate constraints.
    """
    climate = (user_profile.get("climate") or "temperate").lower()
    accords = set(get_accords(perfume))
    penalty = 0.0

    if climate in {"hot", "hot_humid", "hot_dry"}:
        heavy = {"gourmand", "sweet", "amber", "oud", "vanilla"}
        if heavy & accords:
            penalty -= 0.3
            if {"gourmand", "amber"} & accords:
                penalty -= 0.2
    elif climate in {"cold", "cold_dry"}:
        light = {"citrus", "fresh", "herbal", "green"}
        if light & accords and not {"amber", "spicy", "woody"} & accords:
            penalty -= 0.15

    return penalty


def anosmia_penalty(user_profile, perfume) -> float:
    """
    Strong penalty if the user is anosmic to key accords.
    """
    anosmias = [a.lower().strip() for a in user_profile.get("anosmias", []) if a]
    if not anosmias:
        return 0.0

    accords = get_accords(perfume)
    penalty = 0.0
    for blocked in anosmias:
        for accord in accords:
            if blocked and blocked in accord:
                penalty -= 0.7
                break
    return max(penalty, -1.5)


def longevity_fit(user_profile, perfume) -> float:
    """
    Compare desired longevity with the perfume's performance.
    """
    pref = (user_profile.get("longevity_pref") or "normal").lower()
    longevity = (
        perfume.get("longevity")
        or perfume.get("performance")
        or perfume.get("strength")
        or "moderate"
    )
    longevity = longevity.lower().strip()

    if "eternal" in longevity:
        longevity = "eternal"
    elif "long" in longevity or "beast" in longevity:
        longevity = "long"
    elif "weak" in longevity or "poor" in longevity:
        longevity = "weak"
    else:
        longevity = "moderate"

    score = 0.0
    if pref == "beast":
        if longevity in {"long", "eternal"}:
            score += 0.4
        elif longevity == "moderate":
            score += 0.05
        else:
            score -= 0.5
    elif pref == "soft":
        if longevity in {"weak", "moderate"}:
            score += 0.3
        else:
            score -= 0.4
    else:
        if longevity == "moderate":
            score += 0.2
        elif longevity in {"long", "eternal"}:
            score += 0.1
        else:
            score -= 0.2

    return score


def projection_fit(user_profile, perfume) -> float:
    """
    Match sillage/projection intensity with user preference.
    """
    pref = (user_profile.get("projection_pref") or "normal").lower()
    projection = (
        perfume.get("sillage")
        or perfume.get("projection")
        or perfume.get("strength")
        or "moderate"
    )
    projection = projection.lower().strip()

    if "heavy" in projection or "beast" in projection:
        projection = "heavy"
    elif "soft" in projection or "intimate" in projection:
        projection = "soft"
    else:
        projection = "moderate"

    score = 0.0
    if pref in {"strong", "beast"}:
        if projection in {"heavy", "moderate"}:
            score += 0.3
        else:
            score -= 0.3
    elif pref == "soft":
        if projection in {"soft", "moderate"}:
            score += 0.3
        else:
            score -= 0.4
    else:
        if projection == "moderate":
            score += 0.2
        else:
            score -= 0.1

    return score


def vibe_match(user_profile, perfume) -> float:
    """
    Capture simple like/dislike accord preferences with higher influence.
    """
    likes = {item.lower().strip() for item in user_profile.get("likes", []) if item}
    dislikes = {item.lower().strip() for item in user_profile.get("dislikes", []) if item}
    if not likes and not dislikes:
        return 0.0

    accords = set(get_accords(perfume))
    score = 0.0
    for accord in accords:
        if accord in likes:
            score += 0.35
        if accord in dislikes:
            score -= 0.5
    return score


def popularity_score(perfume) -> float:
    """
    Compute a soft popularity/quality boost from rating + votes.
    """
    rating_val = to_float(
        perfume.get("rating_value")
        or perfume.get("Rating Value")
        or perfume.get("rating")
        or 3.5,
        default=3.5,
    )
    rating_count = to_float(
        perfume.get("rating_count")
        or perfume.get("Rating Count")
        or perfume.get("votes")
        or 0,
        default=0.0,
    )

    votes_term = (rating_count ** 0.3) if rating_count > 0 else 0.0
    rating_term = max(rating_val - 3.0, 0.0)

    boost = votes_term * rating_term * 0.3
    return boost
