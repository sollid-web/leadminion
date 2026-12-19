"""Lead score for owner-posted listings: time on market and price cuts."""
from __future__ import annotations


def score_lead(poster_type: str, days_listed: int, price_reduced: bool) -> int:
    """0-100. Owner posts matter most; stale or price-cut listings rank higher."""
    if poster_type != "owner":
        return 0
    score = 50
    score += min(days_listed, 90) // 3  # up to +30 for long-listed
    if price_reduced:
        score += 20
    return min(score, 100)
