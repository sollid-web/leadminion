"""Record what OpenMinion sends to Portal and what Portal sends back.

Runs `openminion doctor --check-turn` with a thin recorder around httpx.
- Full request/response bodies go to portal_capture.jsonl (headers are NOT saved,
  so your API key is never written).
- A short summary is printed at the end. Paste that summary into the chat.

Usage (inside your leadminion folder, venv active, CORTENSOR_API_KEY set):
    python capture_portal.py
"""

from __future__ import annotations

import json
import runpy
import sys
import time

import httpx

OUT = "portal_capture.jsonl"
SUMMARIES: list[dict] = []


def _summarize(request: httpx.Request, response: httpx.Response, seconds: float) -> dict:
    summary: dict = {
        "url": str(request.url),
        "status": response.status_code,
        "seconds": round(seconds, 1),
    }
    try:
        sent = json.loads(request.content or b"{}")
        summary["sent_model"] = sent.get("model")
        summary["sent_messages"] = len(sent.get("messages", []))
        summary["sent_tools"] = len(sent.get("tools", []) or [])
        summary["sent_stream"] = sent.get("stream")
        summary["sent_max_tokens"] = sent.get("max_tokens", sent.get("max_completion_tokens"))
        summary["sent_request_chars"] = len(request.content or b"")
    except Exception:
        summary["sent_parse_error"] = True
    text = response.text
    summary["response_chars"] = len(text)
    try:
        body = json.loads(text)
        choice = (body.get("choices") or [{}])[0]
        message = choice.get("message") or {}
        summary["finish_reason"] = choice.get("finish_reason")
        summary["content_chars"] = len(message.get("content") or "")
        summary["reasoning_chars"] = len(message.get("reasoning") or message.get("reasoning_content") or "")
        summary["tool_calls"] = len(message.get("tool_calls") or [])
        summary["message_keys"] = sorted(message.keys())
        summary["usage"] = body.get("usage")
    except Exception:
        summary["response_not_plain_json"] = True
        summary["response_head"] = text[:300]
    return summary


def _record(request: httpx.Request, response: httpx.Response, seconds: float) -> None:
    if "cortensor" not in str(request.url):
        return
    try:
        response.read()
        entry = {
            "summary": _summarize(request, response, seconds),
            "request_body": (request.content or b"").decode("utf-8", "replace"),
            "response_body": response.text,
        }
        SUMMARIES.append(entry["summary"])
        with open(OUT, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
    except Exception as exc:  # never break the run because of the recorder
        SUMMARIES.append({"recorder_error": f"{type(exc).__name__}: {exc}"})


_orig_send = httpx.Client.send
_orig_asend = httpx.AsyncClient.send


def _send(self, request, **kwargs):
    started = time.time()
    response = _orig_send(self, request, **kwargs)
    _record(request, response, time.time() - started)
    return response


async def _asend(self, request, **kwargs):
    started = time.time()
    response = await _orig_asend(self, request, **kwargs)
    if "cortensor" in str(request.url):
        try:
            await response.aread()
        except Exception:
            pass
    _record(request, response, time.time() - started)
    return response


httpx.Client.send = _send
httpx.AsyncClient.send = _asend


def main() -> int:
    open(OUT, "w").close()
    sys.argv = ["openminion", "doctor", "--check-turn"]
    try:
        runpy.run_module("openminion", run_name="__main__")
    except SystemExit:
        pass
    print("\n===== CAPTURE SUMMARY (paste this) =====")
    if not SUMMARIES:
        print("no requests to Portal were recorded")
    for item in SUMMARIES:
        print(json.dumps(item, indent=2))
    print(f"full bodies saved in {OUT} (contains prompts, no API key)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
