"""
utils/pricing.py

Provider-specific fare estimation formulas.
Based on publicly documented pricing structures for each service type.
All estimates are approximations — not official API prices.
"""

from dataclasses import dataclass
from typing import Optional
import random
import math

# ─── Provider fare configs ───────────────────────────────────────────────────
# Structure: base_fare, per_mile, per_minute, min_fare, service_fee
# Calibrated against typical US urban market rates (mid-2020s)

PROVIDER_CONFIGS = {
    "UberX": {
        "base_fare": 1.20,
        "per_mile": 1.10,
        "per_minute": 0.22,
        "min_fare": 5.00,
        "service_fee": 2.75,
        "color": "#000000",
        "icon": "🚗",
        "category": "Standard",
    },
    "Lyft": {
        "base_fare": 1.00,
        "per_mile": 1.05,
        "per_minute": 0.20,
        "min_fare": 4.50,
        "service_fee": 2.50,
        "color": "#FF00BF",
        "icon": "🩷",
        "category": "Standard",
    },
    "Taxi": {
        "base_fare": 3.00,
        "per_mile": 2.50,
        "per_minute": 0.40,
        "min_fare": 8.00,
        "service_fee": 0.50,
        "color": "#F5C518",
        "icon": "🟡",
        "category": "Standard",
    },
    "UberBlack": {
        "base_fare": 8.00,
        "per_mile": 3.75,
        "per_minute": 0.65,
        "min_fare": 20.00,
        "service_fee": 4.50,
        "color": "#1a1a1a",
        "icon": "🖤",
        "category": "Premium",
    },
    "Lyft Lux": {
        "base_fare": 7.50,
        "per_mile": 3.50,
        "per_minute": 0.60,
        "min_fare": 18.00,
        "service_fee": 4.00,
        "color": "#8B5CF6",
        "icon": "💜",
        "category": "Premium",
    },
}

# Average speed by traffic condition (mph)
SPEED_BY_TRAFFIC = {
    "low": 35,
    "moderate": 22,
    "high": 14,
    "gridlock": 8,
}

# Wait time by time of day (minutes) — higher during surge periods
WAIT_TIME_BY_HOUR = {
    range(0, 6): 3,
    range(6, 9): 7,    # morning rush
    range(9, 16): 4,
    range(16, 20): 8,  # evening rush
    range(20, 24): 5,
}

# Surge multiplier by traffic (rough model)
SURGE_BY_TRAFFIC = {
    "low": 1.0,
    "moderate": 1.2,
    "high": 1.5,
    "gridlock": 2.1,
}


@dataclass
class FareEstimate:
    provider: str
    base_fare: float
    distance_charge: float
    time_charge: float
    service_fee: float
    surge_multiplier: float
    total_fare: float
    duration_minutes: float
    wait_minutes: float
    total_time_minutes: float
    icon: str
    color: str
    category: str


def get_wait_time(hour: int, provider: str, traffic: str) -> float:
    """Estimate wait time in minutes based on hour of day and conditions."""
    base_wait = 4
    for hour_range, wait in WAIT_TIME_BY_HOUR.items():
        if hour in hour_range:
            base_wait = wait
            break

    # Premium vehicles take slightly longer to arrive
    if PROVIDER_CONFIGS[provider]["category"] == "Premium":
        base_wait += 3

    # Traffic doesn't affect wait much (driver density matches demand)
    traffic_factor = {"low": 0.8, "moderate": 1.0, "high": 1.1, "gridlock": 1.2}
    base_wait *= traffic_factor.get(traffic, 1.0)

    # Small random variance to feel realistic
    jitter = random.uniform(-0.5, 0.5)
    return round(max(1.5, base_wait + jitter), 1)


def estimate_fare(
    distance_miles: float,
    traffic: str = "moderate",
    hour: int = 14,
    provider: str = "UberX",
) -> FareEstimate:
    """
    Estimate fare for a given provider using their pricing formula.
    Returns a FareEstimate dataclass.
    """
    cfg = PROVIDER_CONFIGS[provider]
    speed = SPEED_BY_TRAFFIC.get(traffic, 22)
    surge = SURGE_BY_TRAFFIC.get(traffic, 1.0)

    duration_minutes = (distance_miles / speed) * 60

    base = cfg["base_fare"]
    dist_charge = distance_miles * cfg["per_mile"]
    time_charge = duration_minutes * cfg["per_minute"]
    fee = cfg["service_fee"]

    subtotal = base + dist_charge + time_charge + fee
    subtotal_surged = subtotal * surge
    total = max(subtotal_surged, cfg["min_fare"])

    wait = get_wait_time(hour, provider, traffic)
    total_time = duration_minutes + wait

    return FareEstimate(
        provider=provider,
        base_fare=round(base, 2),
        distance_charge=round(dist_charge, 2),
        time_charge=round(time_charge, 2),
        service_fee=round(fee, 2),
        surge_multiplier=round(surge, 2),
        total_fare=round(total, 2),
        duration_minutes=round(duration_minutes, 1),
        wait_minutes=round(wait, 1),
        total_time_minutes=round(total_time, 1),
        icon=cfg["icon"],
        color=cfg["color"],
        category=cfg["category"],
    )


def estimate_all_providers(
    distance_miles: float,
    traffic: str = "moderate",
    hour: int = 14,
) -> list[FareEstimate]:
    """Run fare estimation across all providers and return list of estimates."""
    return [
        estimate_fare(distance_miles, traffic, hour, provider)
        for provider in PROVIDER_CONFIGS
    ]