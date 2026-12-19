"""Evidence guard: an 'owner' label only survives if the model's quote is really in the listing
AND the quote states ownership. Everything else is downgraded to 'unclear'.
Patterns are author-written (general ownership language), fixed before any held-out model run."""
from __future__ import annotations

import re

from .models import Listing, Verdict

OWNER_STATEMENTS = [
    r"\bby owner\b", r"\bfsbo\b", r"\bsold by owner\b", r"\bowner here\b", r"\bhomeowner\b", r"\bi own\b",
    r"\bregistered owner\b", r"\bdirect from the (home)?owner\b", r"\bprivate sale\b",
    r"\b(my|our) (own |late \w+'s |family )?(home|house|flat|apartment|property|compound|studio|terrace)\b",
    r"\bwe are selling\b", r"\bi am selling\b", r"\bi'm selling\b", r"\b(myself|ourselves)\b",
    r"\bno (agents|realtors|brokers|agencies)\b", r"\bi bought\b", r"\bour family\b",
]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", text.lower())).strip()


def evidence_in_text(evidence: str, listing: Listing) -> bool:
    ev = _norm(evidence)
    return bool(ev) and ev in _norm(f"{listing.title} {listing.description}")


def apply_guard(verdict: Verdict, listing: Listing) -> Verdict:
    if verdict.poster_type == "unclear":
        return verdict
    if not evidence_in_text(verdict.evidence, listing):
        return Verdict(id=verdict.id, poster_type="unclear", evidence="downgraded: quote not found in listing")
    if verdict.poster_type == "owner" and not any(re.search(p, verdict.evidence, re.I) for p in OWNER_STATEMENTS):
        return Verdict(id=verdict.id, poster_type="unclear", evidence="downgraded: quote states no ownership")
    return verdict
