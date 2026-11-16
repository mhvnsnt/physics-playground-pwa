#!/bin/bash
# A2b monitor: wait for waiter-4 (pid 1960) to claim the slot.
# Exits 0 on SLOT-CLAIMED, 2 if the waiter dies unclaimed, 1 on timeout.
W=/home/hatch/workspace/adri-deform-work
LOG="$W/monitor_rear2b.log"
: > "$LOG"
echo "$(date '+%F %T') MONITOR-START waiter_pid=1960 deadline=10:20Z" >> "$LOG"
while :; do
  if [ -f "$W/SLOT-CLAIMED" ]; then echo "$(date '+%F %T') SLOT-CLAIMED seen" >> "$LOG"; echo CLAIMED; exit 0; fi
  if ! kill -0 1960 2>/dev/null; then echo "$(date '+%F %T') WAITER-DEAD no claim" >> "$LOG"; echo WAITER-DEAD; exit 2; fi
  if [ "$(date +%s)" -ge "$(date -d '2026-11-06 10:20:00 UTC' +%s)" ]; then echo "$(date '+%F %T') TIMEOUT 10:20Z" >> "$LOG"; echo TIMEOUT; exit 1; fi
  echo "$(date '+%F %T') wait" >> "$LOG"
  sleep 60
done
