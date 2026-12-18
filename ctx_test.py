"""Does Portal's oss-20b see a long prompt, or is it cut off at 4096 tokens?

Two calls, no OpenMinion involved:
  1. baseline: a tiny prompt, to measure plain latency.
  2. long:     ~40,000 characters with three secret codes hidden at the START,
               MIDDLE and END of the text. The model is asked to list all three.
If a code is missing from the answer, that part of the prompt never reached the model.

Usage (venv active, CORTENSOR_API_KEY set in this terminal):
    python ctx_test.py
Prints a short report. Your API key is read from the environment and never printed.
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

URL = os.environ.get("PORTAL_URL", "https://api.cortensor.app/v1/chat/completions")
KEY = os.environ.get("CORTENSOR_API_KEY")
if not KEY:
    sys.exit("CORTENSOR_API_KEY is not set in this terminal. Set it first.")

CODES = ["CODE-ALPHA-7391", "CODE-BRAVO-4482", "CODE-CHARLIE-5528"]


def call(label: str, prompt: str, timeout: int = 300) -> dict:
    body = json.dumps({"model": "oss-20b", "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(
        URL,
        data=body,
        headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"},
    )
    started = time.time()
    status, data = None, {}
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            data = json.loads(response.read())
    except urllib.error.HTTPError as exc:
        status = exc.code
        data = {"http_error_body": exc.read().decode("utf-8", "replace")[:500]}
    except Exception as exc:
        data = {"error": f"{type(exc).__name__}: {exc}"}
    seconds = round(time.time() - started, 1)
    choice = (data.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    content = message.get("content") or ""
    result = {
        "label": label,
        "request_chars": len(prompt),
        "http_status": status,
        "seconds": seconds,
        "finish_reason": choice.get("finish_reason"),
        "usage": data.get("usage"),
        "content": content[:500],
        "reasoning_chars": len(message.get("reasoning") or ""),
    }
    if "http_error_body" in data or "error" in data:
        result["problem"] = data.get("http_error_body") or data.get("error")
    return result


def main() -> int:
    filler = "The sky is blue and the grass is green. " * 500  # about 20,000 characters
    long_prompt = (
        "Below is a long text with three secret codes hidden in it.\n\n"
        f"{CODES[0]}\n{filler}\n{CODES[1]}\n{filler}\n{CODES[2]}\n\n"
        "Question: list all three secret codes you can find in the text above, exactly as written."
    )
    results = [call("baseline", "Reply with the single word: ready"), call("long", long_prompt)]
    long_result = results[1]
    found = [code for code in CODES if code in long_result["content"]]
    report = {"results": results, "codes_found_in_answer": found, "codes_expected": CODES}
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
