#!/bin/bash
# Pond coordinator slot watcher — re-armed after the 76cfe326 coordinator died.
# Watches for waiter pid 1789's claim file, or for the waiter dying.
# Exits 0 CLAIMED when ~/workspace/BLENDER-LOCK/pond-coord appears.
# Exits 1 WAITER-DEAD if the waiter pid is gone with no claim.
# Exits 1 TIMEOUT after the horizon (reaper-safe: ~100 min, reaper kills ~2h).
# Usage: pond_watch_slot.sh [waiter_pid] [horizon_seconds]
WAITER="${1:-1789}"
HORIZON="${2:-6000}"
RESULT_FILE=~/workspace/pond-boots-work/pond_watch_result.txt
START=$(date +%s)
while true; do
  if [ -f ~/workspace/BLENDER-LOCK/pond-coord ]; then
    echo "CLAIMED: $(cat ~/workspace/BLENDER-LOCK/pond-coord) at $(date -u +%FT%TZ)" | tee -a "$RESULT_FILE"
    exit 0
  fi
  if ! kill -0 "$WAITER" 2>/dev/null; then
    echo "WAITER-DEAD: pid $WAITER gone with no claim at $(date -u +%FT%TZ)" | tee -a "$RESULT_FILE"
    exit 1
  fi
  NOW=$(date +%s)
  if [ $((NOW - START)) -ge "$HORIZON" ]; then
    echo "TIMEOUT: no claim after ${HORIZON}s at $(date -u +%FT%TZ); waiter still alive: $(kill -0 "$WAITER" 2>/dev/null && echo yes || echo no)" | tee -a "$RESULT_FILE"
    exit 1
  fi
  sleep 60
done
