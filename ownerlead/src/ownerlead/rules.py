"""Deterministic baseline: keyword rules. The model has to beat this."""

from __future__ import annotations

import re

from .models import Listing

AGENT_CUES = [
    r"\bbrokerage\b", r"\brealty\b", r"\blicen[sc]ed\b", r"\bmls\b", r"\blisting agent\b",
    r"\bour team\b", r"\bdre\s*#", r"\bbroker\b", r"\brealtor\b", r"\bopen house hosted by\b",
]
OWNER_CUES = [
    r"\bby owner\b", r"\bfsbo\b", r"\bmy home\b", r"\bwe are selling\b", r"\bno agents\b",
    r"\bno realtors\b", r"\bi bought\b", r"\bour family\b", r"\bi am selling\b",
]


def _hits(patterns: list[str], text: str) -> int:
    return sum(1 for p in patterns if re.search(p, text, re.I))


def classify(listing: Listing) -> str:
    text = f"{listing.title} {listing.description}"
    agent, owner = _hits(AGENT_CUES, text), _hits(OWNER_CUES, text)
    if agent > owner:
        return "agent"
    if owner > agent:
        return "owner"
    return "unclear"
