from typing import List


def rank(items: List, key=lambda c: c.matching_score) -> List:
    """Sort descending by score; ties broken by name for a stable, deterministic order."""
    return sorted(items, key=lambda c: (-key(c), (getattr(c, "name", "") or "").lower()))


def classify(score: float) -> str:
    if score >= 70:
        return "high"
    if score >= 45:
        return "review"
    return "low"
