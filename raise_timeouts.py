"""Raise OpenMinion's turn time limits so slow Portal calls can finish.

Why: the default chat-turn limit is 90 seconds, but one OpenMinion turn can need
several model calls and Portal answers in 20-120 seconds each, so turns were cut
off with TurnTimeoutError at ~91 seconds.

What it changes (in .openminion/agents.json, inside the folder you run it from):
    runtime.chat_turn_timeout_seconds   90   -> 900
    runtime.brain_turn_timeout_seconds  300  -> 1200
It first saves a backup next to the file (agents.json.bak) and prints before/after.
It never touches any key or provider setting.

Usage (from your leadminion folder):
    python raise_timeouts.py                # uses .openminion/agents.json here
    python raise_timeouts.py PATH CHAT BRAIN  # optional: another file / other values
"""

from __future__ import annotations

import json
import shutil
import sys

path = sys.argv[1] if len(sys.argv) > 1 else ".openminion/agents.json"
chat = float(sys.argv[2]) if len(sys.argv) > 2 else 900.0
brain = int(sys.argv[3]) if len(sys.argv) > 3 else 1200

with open(path, encoding="utf-8") as handle:
    config = json.load(handle)

runtime = config.setdefault("runtime", {})
before = {
    "chat_turn_timeout_seconds": runtime.get("chat_turn_timeout_seconds"),
    "brain_turn_timeout_seconds": runtime.get("brain_turn_timeout_seconds"),
}

shutil.copyfile(path, path + ".bak")
runtime["chat_turn_timeout_seconds"] = chat
runtime["brain_turn_timeout_seconds"] = brain

with open(path, "w", encoding="utf-8") as handle:
    json.dump(config, handle, indent=2)
    handle.write("\n")

print("file:  ", path, "(backup saved as", path + ".bak)")
print("before:", before)
print("after: ", {"chat_turn_timeout_seconds": chat, "brain_turn_timeout_seconds": brain})
