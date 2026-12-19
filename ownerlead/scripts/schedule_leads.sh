#!/usr/bin/env bash
# Create a recurring "new owner leads" task. Scheduled tasks are an OpenMinion CLI surface and
# only run while the OpenMinion daemon runs (`openminion daemon`).
# Usage: OPENMINION_CONFIG=/path/to/agents.json scripts/schedule_leads.sh Riverton
set -euo pipefail
CITY="${1:-Riverton}"
openminion schedule create --name "ownerlead-new-leads-$CITY" --every-ms 86400000 \
  --instruction "Run: ownerlead leads --city $CITY   (classifies only listings not seen before and ranks owner leads)"
