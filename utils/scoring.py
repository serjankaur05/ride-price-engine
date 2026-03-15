"""
utils/scoring.py

Recommendation scoring logic for comparing ride options.
Exposes raw 0-100 scores per provider so the UI can render score bars.
"""

from dataclasses import dataclass
from utils.pricing import FareEstimate


@dataclass
class ProviderScore:
    provider: str
    price_score: float      # 0–100, higher = cheaper relative to field
    speed_score: float      # 0–100, higher = faster relative to field
    value_score: float      # 0–100, weighted composite (60% price, 40% time)
    is_cheapest: bool
    is_fastest: bool
    is_best_value: bool


def score_all(estimates: list[FareEstimate]) -> dict[str, ProviderScore]:
    """
    Compute normalised 0–100 scores for every provider.
    All scores are relative — 100 means best-in-field for that dimension.
    """
    if not estimates:
        return {}

    fares = [e.total_fare for e in estimates]
    times = [e.total_time_minutes for e in estimates]
    fare_min, fare_max = min(fares), max(fares)
    time_min, time_max = min(times), max(times)

    def norm_price(fare):
        if fare_max == fare_min:
            return 1.0
        return 1.0 - (fare - fare_min) / (fare_max - fare_min)

    def norm_time(t):
        if time_max == time_min:
            return 1.0
        return 1.0 - (t - time_min) / (time_max - time_min)

    raw = {}
    for e in estimates:
        ps = norm_price(e.total_fare)
        ts = norm_time(e.total_time_minutes)
        raw[e.provider] = (ps, ts, 0.60 * ps + 0.40 * ts)

    cheapest_p   = min(estimates, key=lambda e: e.total_fare).provider
    fastest_p    = min(estimates, key=lambda e: e.total_time_minutes).provider
    best_value_p = max(estimates, key=lambda e: raw[e.provider][2]).provider

    return {
        e.provider: ProviderScore(
            provider=e.provider,
            price_score=round(raw[e.provider][0] * 100),
            speed_score=round(raw[e.provider][1] * 100),
            value_score=round(raw[e.provider][2] * 100),
            is_cheapest=(e.provider == cheapest_p),
            is_fastest=(e.provider == fastest_p),
            is_best_value=(e.provider == best_value_p),
        )
        for e in estimates
    }


def tag_recommendations(estimates: list[FareEstimate]) -> dict[str, str]:
    """Returns {provider: tag_string}."""
    scores = score_all(estimates)
    result = {}
    for p, s in scores.items():
        tags = []
        if s.is_cheapest:   tags.append("🏆 Cheapest")
        if s.is_fastest:    tags.append("⚡ Fastest")
        if s.is_best_value: tags.append("💎 Best Value")
        result[p] = " · ".join(tags)
    return result


def rank_by_preference(
    estimates: list[FareEstimate],
    preference: str = "best_value",
) -> list[FareEstimate]:
    """Sort estimates by user preference: cheapest | fastest | best_value."""
    scores = score_all(estimates)
    if preference == "cheapest":
        return sorted(estimates, key=lambda e: e.total_fare)
    elif preference == "fastest":
        return sorted(estimates, key=lambda e: e.total_time_minutes)
    else:
        return sorted(estimates, key=lambda e: scores[e.provider].value_score, reverse=True)