"""Ranking and the approval-gated contact reveal."""
from __future__ import annotations

from typing import Any, Callable

from openminion import Agent

from . import scoring
from .models import Listing
from .tools import reveal_contact

Decider = Callable[[str, dict[str, Any], str], bool]


def rank_leads(listings: list[Listing], poster_types: dict[str, str]) -> list[tuple[Listing, int]]:
    """Owner leads only, best first. Pure application logic, no model."""
    ranked = [
        (x, scoring.score_lead(poster_types.get(x.id, "unclear"), x.days_listed, x.price_reduced))
        for x in listings
    ]
    return sorted([r for r in ranked if r[1] > 0], key=lambda r: (-r[1], r[0].id))


def make_decider(mode: str, ask: Callable[[str], str] = input, say: Callable[[str], None] = print) -> Decider:
    """Operator decision for the runtime's approval callback.

    Only reveal_contact can ever be allowed, and an allowance is used once.
    mode: 'ask' (prompt the operator), 'allow' (scripted allow-once), 'deny'.
    """
    used = False

    def decide(tool_name: str, args: dict[str, Any], approval_id: str) -> bool:
        nonlocal used
        if tool_name != "reveal_contact":
            say(f"approval: denied unrequested tool {tool_name}")
            return False
        if used:
            say("approval: allowance already used, denied")
            return False
        target = args.get("listing_id", "?")
        if mode == "ask":
            ok = ask(f"Reveal seller contact for {target}? [y/N] ").strip().lower() == "y"
        else:
            ok = mode == "allow"
        say(f"approval: {'ALLOWED' if ok else 'DENIED'} reveal_contact({target})")
        used = used or ok
        return ok

    return decide


def reveal_via_agent(
    listing_id: str, decider: Decider, config_path: str | None = None, agent_id: str | None = None,
    session_id: str | None = None, timeout_seconds: float = 400,
) -> str:
    with Agent(
        config_path=config_path, agent_id=agent_id, session_id=session_id,
        instructions="Call reveal_contact for the requested listing id, then reply with the contact it returns. "
                     "If the call is not allowed, say the contact was not revealed.",
        tools=[reveal_contact],
    ) as agent:
        return agent.run(f"Reveal the contact for listing {listing_id}",
                         timeout_seconds=timeout_seconds, approval_callback=decider).text
