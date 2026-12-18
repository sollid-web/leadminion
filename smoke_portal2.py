"""Stricter smoke test with per-call evidence.

For each run (forced tool / model chooses) it records:
  - every HTTP call OpenMinion makes to Portal: seconds, status, finish_reason,
    how many tools were sent, and the error body if the call failed
  - whether the tool function really executed (counter inside the tool)
  - the final text the agent returned
A run PASSES only if the tool really executed AND the final text contains the
tool's answer ("ready") AND it is not an internal "unverified" error message.

Usage (venv active, CORTENSOR_API_KEY set):
    python smoke_portal2.py [runs_per_mode]     (default 1)
Writes smoke2_results.json (no key is stored; request/response bodies are not saved).
"""

from __future__ import annotations

import json
import os
import platform
import sys
import time

import httpx

from openminion import Agent, ProviderError, TurnTimeoutError, __version__, tool

HOST_FILTER = os.environ.get("RECORD_HOST", "cortensor")
CALL_LOG: list[dict] = []
CURRENT = {"label": ""}
CALLS: list[str] = []


def _log(request: httpx.Request, response: httpx.Response | None, seconds: float, error: str = "") -> None:
    if HOST_FILTER not in str(request.url):
        return
    record: dict = {"run": CURRENT["label"], "seconds": round(seconds, 1)}
    try:
        sent = json.loads(request.content or b"{}")
        record["sent_tools"] = len(sent.get("tools", []) or [])
        record["sent_chars"] = len(request.content or b"")
    except Exception:
        pass
    if response is None:
        record["transport_error"] = error[:200]
    else:
        record["status"] = response.status_code
        try:
            response.read()
            body = json.loads(response.text)
            if response.status_code == 200:
                choice = (body.get("choices") or body.get("message") and [body] or [{}])[0]
                message = choice.get("message") or {}
                record["finish_reason"] = choice.get("finish_reason")
                record["content_chars"] = len(message.get("content") or "")
                record["tool_calls"] = len(message.get("tool_calls") or [])
            else:
                record["error_body"] = json.dumps(body)[:300]
        except Exception:
            record["error_body"] = (response.text or "")[:300]
    CALL_LOG.append(record)


_orig_send = httpx.Client.send


def _send(self, request, **kwargs):
    started = time.time()
    try:
        response = _orig_send(self, request, **kwargs)
    except Exception as exc:
        _log(request, None, time.time() - started, f"{type(exc).__name__}: {exc}")
        raise
    _log(request, response, time.time() - started)
    return response


httpx.Client.send = _send


@tool(min_scope="READ_ONLY", idempotent=True)
def lookup_order(order_id: str) -> str:
    """Return the current status for one order."""

    CALLS.append(order_id)
    return f"order {order_id}: ready"


def one_run(index: int, mode: str) -> dict:
    CALLS.clear()
    label = f"{mode}-{index}"
    CURRENT["label"] = label
    forced = ["lookup_order"] if mode == "forced" else []
    record: dict = {"run": label, "mode": mode}
    started = time.time()
    text = ""
    try:
        with Agent(
            instructions="Use lookup_order and answer in one sentence.",
            tools=[lookup_order],
            forced_tools=forced,
            session_id=f"smoke2-{os.getpid()}-{label}",
        ) as agent:
            result = agent.run("Check order A-104")
        text = result.text or ""
        record["metadata"] = str(getattr(result, "metadata", ""))[:400]
    except ProviderError as exc:
        record["error"] = f"ProviderError {exc.code}: {exc.message}"[:300]
    except TurnTimeoutError:
        record["error"] = "TurnTimeoutError"
    except Exception as exc:
        record["error"] = f"{type(exc).__name__}: {exc}"[:300]
    record["seconds"] = round(time.time() - started, 1)
    record["tool_called"] = bool(CALLS)
    record["text"] = text[:300]
    record["passed"] = bool(CALLS) and "ready" in text.lower() and "unverified" not in text.lower() and "error" not in record
    return record


def main() -> int:
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    records = [one_run(i, mode) for mode in ("forced", "model_choice") for i in range(1, runs + 1)]
    report = {
        "openminion_version": __version__,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "records": records,
        "portal_calls": CALL_LOG,
    }
    with open("smoke2_results.json", "w", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print("\n===== SMOKE2 SUMMARY (paste this) =====")
    for r in records:
        print(f"{r['run']}: passed={r['passed']} tool_called={r['tool_called']} seconds={r['seconds']} error={r.get('error')}")
        print(f"   text: {r['text'][:200]!r}")
    print("portal calls:")
    for c in CALL_LOG:
        print("  ", json.dumps(c))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
