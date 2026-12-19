"""Agent tools. Read-only, over the synthetic fixture only."""
from __future__ import annotations

from openminion import tool

from . import scoring
from .data import load_listings as _load


@tool(min_scope="READ_ONLY", idempotent=True)
def list_listings(city: str) -> str:
    """List listing ids, titles and days listed for one city."""
    rows = _load(city=city)
    return "\n".join(f"{x.id} | {x.title} | {x.days_listed}d" for x in rows) or "no listings"


@tool(min_scope="READ_ONLY", idempotent=True)
def lead_score(poster_type: str, days_listed: int, price_reduced: bool) -> int:
    """Score a lead 0-100 from poster type (owner/agent/unclear), days listed and price cuts."""
    return scoring.score_lead(poster_type, days_listed, price_reduced)


@tool(dangerous=True)
def reveal_contact(listing_id: str) -> str:
    """Reveal the seller contact (name and phone) for one listing id. Requires operator approval."""
    for item in _load():
        if item.id == listing_id:
            return f"{item.contact_name}: {item.contact_phone}"
    return "listing not found"
