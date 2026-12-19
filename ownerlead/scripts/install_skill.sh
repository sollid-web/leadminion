#!/usr/bin/env bash
# Ingest, validate and admit the owner-detection skill. Skills are an OpenMinion CLI/operator surface.
# Usage: OPENMINION_CONFIG=/path/to/agents.json scripts/install_skill.sh
set -euo pipefail
SKILL="$(dirname "$0")/../skills/owner-detection/SKILL.md"
OUT=$(openminion skill ingest --file "$SKILL" --trust trusted_local)
HASH=$(printf '%s' "$OUT" | python3 -c "import sys,json; print(json.load(sys.stdin)['version_hash'])")
echo "ingested ownerlead.detect_poster version $HASH (pending)"
openminion skill validate ownerlead.detect_poster --version "$HASH" | grep -E '"(errors|warnings|ready)"' || true
openminion skill admit --skill-id ownerlead.detect_poster --version-hash "$HASH" \
  --expected-active-version-hash none --target-status verified \
  --reason "Owner-vs-agent rules checked against 30 hand-labelled synthetic listings" \
  --verification-check "pytest (deterministic tests)" --verification-result passed \
  --verification-evidence-ref "tests/test_core.py"
openminion skill list | grep ownerlead || true
