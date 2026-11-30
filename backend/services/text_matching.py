"""Weighted, local-only text similarity. No external dependencies."""
from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Dict, List, Tuple

from backend.schemas.matching import ItemInput, MatchCandidate, TextMatchResponse

_TOKEN_RE = re.compile(r"[a-z0-9]+")

WEIGHTS: Dict[str, float] = {
    "category": 0.30,
    "tags": 0.25,
    "description": 0.35,
    "location": 0.10,
}


def _tokens(text: str) -> set[str]:
    return set(_TOKEN_RE.findall((text or "").lower()))


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def _ratio(a: str, b: str) -> float:
    if not a and not b:
        return 0.0
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _category_score(lost: ItemInput, found: ItemInput) -> float:
    if not lost.category or not found.category:
        return 0.0
    if lost.category.strip().lower() == found.category.strip().lower():
        return 1.0
    return _ratio(lost.category, found.category) * 0.7


def _tag_score(lost: ItemInput, found: ItemInput) -> float:
    return _jaccard(set(lost.tags), set(found.tags))


def _description_score(lost: ItemInput, found: ItemInput) -> float:
    j = _jaccard(_tokens(lost.description), _tokens(found.description))
    r = _ratio(lost.description, found.description)
    return 0.6 * j + 0.4 * r


def _location_score(lost: ItemInput, found: ItemInput) -> float:
    if not lost.location or not found.location:
        return 0.0
    return _ratio(lost.location, found.location)


def _confidence(score: float) -> str:
    if score >= 0.7:
        return "high"
    if score >= 0.4:
        return "medium"
    return "low"


def _reasons(lost: ItemInput, found: ItemInput, breakdown: Dict[str, float]) -> List[str]:
    reasons: List[str] = []
    if breakdown["category"] >= 0.9:
        reasons.append(f"Same category reported: '{lost.category}'.")
    elif breakdown["category"] >= 0.4:
        reasons.append("Categories are similar but not identical.")
    if breakdown["tags"] >= 0.5:
        shared = sorted(set(lost.tags) & set(found.tags))
        reasons.append(f"Shared tags: {', '.join(shared)}.")
    if breakdown["description"] >= 0.4:
        reasons.append("Descriptions share significant vocabulary.")
    elif breakdown["description"] >= 0.15:
        reasons.append("Descriptions share some vocabulary.")
    if breakdown["location"] >= 0.6:
        reasons.append("Reported locations are similar.")
    if not reasons:
        reasons.append("Weak textual overlap across all signals.")
    return reasons


def match_text(lost: ItemInput, found: ItemInput) -> Tuple[TextMatchResponse, float]:
    parts = {
        "category": _category_score(lost, found),
        "tags": _tag_score(lost, found),
        "description": _description_score(lost, found),
        "location": _location_score(lost, found),
    }
    score = sum(parts[k] * WEIGHTS[k] for k in WEIGHTS)
    score = round(min(max(score, 0.0), 1.0), 4)

    candidate = MatchCandidate(
        score=score,
        confidence=_confidence(score),
        reasons=_reasons(lost, found, parts),
    )
    response = TextMatchResponse(
        candidates=[candidate],
        breakdown={k: round(parts[k] * WEIGHTS[k], 4) for k in WEIGHTS},
    )
    return response, score