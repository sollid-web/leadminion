"""Smoke test: does a real model on Cortensor Portal call a Python tool through OpenMinion?

Runs the same one-tool task several times in two modes and records evidence that
does not depend on the model's own words:
  - forced:       forced_tools=["lookup_order"]  (the SDK must make the tool run)
  - model_choice: the model decides whether to call the tool
"tool_called" comes from a counter inside the tool function itself, so it only
goes up if the tool really executed.

Usage:  python smoke_portal.py [runs_per_mode]      (default 3)
Output: prints a summary and writes smoke_results.json (no secrets are recorded).
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time

from openminion import Agent, ProviderError, TurnTimeoutError, __version__, tool

CALLS: list[str] = []


@tool(min_scope="READ_ONLY", idempotent=True)
def lookup_order(order_id: str) -> str:
    """Return the current status for one order."""

    CALLS.append(order_id)
    return f"order {order_id}: ready"


def one_run(index: int, mode: str) -> dict:
    CALLS.clear()
    forced = ["lookup_order"] if mode == "forced" else []
    record: dict = {"run": index, "mode": mode}
    started = time.time()
    try:
        with Agent(
            instructions="Use lookup_order and answer in one sentence.",
            tools=[lookup_order],
            forced_tools=forced,
            session_id=f"smoke-{os.getpid()}-{mode}-{index}",
        ) as agent:
            result = agent.run("Check order A-104")
        record["ok"] = True
        record["text"] = (result.text or "")[:200]
    except ProviderError as exc:
        record["ok"] = False
        record["error"] = f"ProviderError {exc.code}: {exc.message}"[:300]
    except TurnTimeoutError:
        record["ok"] = False
        record["error"] = "TurnTimeoutError"
    except Exception as exc:  # keep going so one failure does not hide the rest
        record["ok"] = False
        record["error"] = f"{type(exc).__name__}: {exc}"[:300]
    record["seconds"] = round(time.time() - started, 1)
    record["tool_called"] = bool(CALLS)
    return record


def main() -> int:
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    records = [one_run(i, mode) for mode in ("forced", "model_choice") for i in range(1, runs + 1)]
    report = {
        "openminion_version": __version__,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "runs_per_mode": runs,
        "records": records,
    }
    with open("smoke_results.json", "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    for mode in ("forced", "model_choice"):
        rows = [r for r in records if r["mode"] == mode]
        ok = sum(r["ok"] for r in rows)
        called = sum(r["tool_called"] for r in rows)
        slowest = max(r["seconds"] for r in rows)
        print(f"{mode}: {ok}/{len(rows)} runs ok, tool really executed in {called}/{len(rows)}, slowest {slowest}s")
    print("details written to smoke_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
