#!/bin/bash
# Pond coordinator lock poller — script file only (never inline pgrep polls).
# Exits 0 when the Blender slot is genuinely free AND claimed by us.
# Usage: pond_wait_free.sh <claim-name> [timeout_seconds]
CLAIM="${1:?claim name required}"; TIMEOUT="${2:-7200}"
START=$(date +%s)
while true; do
  if ! pgrep -x blender >/dev/null 2>&1 && [ ! -d ~/workspace/BLENDER-LOCK ]; then
    if mkdir ~/workspace/BLENDER-LOCK 2>/dev/null; then
      echo "pond-coord $CLAIM pid=$$ started=$(date -u +%FT%TZ)" > ~/workspace/BLENDER-LOCK/pond-coord
      echo "CLAIMED by pond-coord $CLAIM at $(date -u +%FT%TZ)"
      exit 0
    fi
  fi
  NOW=$(date +%s)
  if [ $((NOW - START)) -ge "$TIMEOUT" ]; then echo "TIMEOUT waiting for free slot"; exit 1; fi
  sleep 30
done
