"""Model-backed owner-vs-agent classification through the OpenMinion SDK."""
from __future__ import annotations

import json
from typing import Callable

from openminion import Agent, tool

from .models import BatchResult, Listing, Verdict

INSTRUCTIONS = (
    "You label real-estate listings by who posted them. For each listing return poster_type: "
    "'owner' if the home's owner is selling it directly, 'agent' if a broker, realtor or agent posted it "
    "(brokerage names, licence or MLS numbers, 'our team', 'listing agent', 'owner's representative'), "
    "'unclear' if the text does not show who posted it. A mention of a realtor by an owner does NOT make it an agent post. "
    "Give a short evidence quote from the listing. Return one verdict per listing id, no extras."
)

TEXT_INSTRUCTIONS = (
    INSTRUCTIONS
    + ' Reply with ONLY a JSON object and nothing else, in this exact shape: '
    '{"verdicts":[{"id":"L001","poster_type":"owner","evidence":"short quote"}]}'
)

TOOL_INSTRUCTIONS = (
    INSTRUCTIONS
    + " For EVERY listing, call the record_verdict tool once with the listing id, poster_type and a short evidence quote. "
    "After all listings are recorded, reply with the single word: done."
)

Classifier = Callable[[list[Listing]], BatchResult]


class VerdictCollector:
    """Collects verdicts from tool calls. Invalid ones are kept out, so they count as unanswered."""

    def __init__(self) -> None:
        self.verdicts: dict[str, Verdict] = {}
        self.rejected: list[str] = []

    def record(self, id: str, poster_type: str, evidence: str) -> str:
        try:
            self.verdicts[id] = Verdict(id=id, poster_type=poster_type, evidence=evidence)
        except Exception:
            self.rejected.append(id)
            return "rejected: poster_type must be owner, agent or unclear"
        return "recorded"

    def result(self) -> BatchResult:
        return BatchResult(verdicts=list(self.verdicts.values()))


def parse_batch_json(text: str) -> BatchResult:
    """Pull the JSON object out of a text reply and validate it. Raises ValueError if unusable."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        raise ValueError(f"no JSON object in reply: {text[:120]!r}")
    try:
        return BatchResult.model_validate(json.loads(text[start : end + 1]))
    except Exception as exc:
        raise ValueError(f"invalid JSON verdicts: {exc}") from exc


def make_openminion_classifier(
    config_path: str | None = None,
    agent_id: str | None = None,
    timeout_seconds: float = 600,
    mode: str = "tool",
    max_attempts: int = 3,
    force: bool = True,
) -> Classifier:
    def run(batch: list[Listing]) -> BatchResult:
        payload = [{"id": x.id, "title": x.title, "description": x.description} for x in batch]
        if mode == "tool":
            collector = VerdictCollector()
            meta = {"attempts": 0, "texts": []}

            @tool(min_scope="READ_ONLY", idempotent=True)
            def record_verdict(id: str, poster_type: str, evidence: str) -> str:
                """Record the poster type (owner, agent or unclear) and an evidence quote for one listing id."""
                return collector.record(id, poster_type, evidence)

            for _ in range(max_attempts):
                pending = [x for x in batch if x.id not in collector.verdicts]
                if not pending:
                    break
                meta["attempts"] += 1
                ask = [{"id": x.id, "title": x.title, "description": x.description} for x in pending]
                with Agent(
                    config_path=config_path,
                    agent_id=agent_id,
                    instructions=TOOL_INSTRUCTIONS,
                    tools=[record_verdict],
                    forced_tools=["record_verdict"] if force else None,
                ) as agent:
                    reply = agent.run(json.dumps(ask), timeout_seconds=timeout_seconds)
                meta["texts"].append(str(reply.text)[:160])
            meta["rejected"] = list(collector.rejected)
            run.last_meta = meta
            return collector.result()
        if mode == "text":
            with Agent(
                config_path=config_path, agent_id=agent_id, instructions=TEXT_INSTRUCTIONS
            ) as agent:
                reply = agent.run(json.dumps(payload), timeout_seconds=timeout_seconds).text
            return parse_batch_json(reply)
        with Agent(
            config_path=config_path,
            agent_id=agent_id,
            instructions=INSTRUCTIONS,
            output_type=BatchResult,
        ) as agent:
            return agent.run(json.dumps(payload), timeout_seconds=timeout_seconds).output

    run.last_meta = {}
    return run
