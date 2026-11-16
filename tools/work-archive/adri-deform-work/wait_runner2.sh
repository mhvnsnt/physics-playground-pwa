#!/bin/bash
# Sequenced-runner wait: poll every 5 min for a genuinely free Blender window.
# Free = no blender process AND no run_chunks.sh driver, sustained over 2
# consecutive checks (10 min), so a transient between-chunk gap (driver
# relaunches within 120 s) cannot be mistaken for a free window.
# Exits 0 with FREE when the window opens, 1 with TIMEOUT after 3 h.
LOG=~/workspace/adri-deform-work/wait_runner.log
FREE_COUNT=0
echo "$(date '+%F %T') WAIT-RESTART remaining budget ~1h40m to 14:45 UTC deadline" >> "$LOG"
for i in $(seq 1 20); do
  B=$(pgrep -x blender | tr '\n' ' ')
  D=$(pgrep -f "run_chunks.sh" | tr '\n' ' ')
  if [ -z "$B" ] && [ -z "$D" ]; then
    FREE_COUNT=$((FREE_COUNT + 1))
    echo "$(date '+%F %T') check $i: FREE ($FREE_COUNT/2) blender=none driver=none" >> "$LOG"
    if [ "$FREE_COUNT" -ge 2 ]; then
      echo "$(date '+%F %T') WINDOW-FREE sustained 10 min" >> "$LOG"
      echo "FREE"
      exit 0
    fi
  else
    FREE_COUNT=0
    echo "$(date '+%F %T') check $i: BUSY blender=[$B] driver=[$D] load=$(uptime | awk -F'load average: ' '{print $2}')" >> "$LOG"
  fi
  sleep 300
done
echo "$(date '+%F %T') TIMEOUT after 3h — blender=[$(pgrep -x blender | tr '\n' ' ')] driver=[$(pgrep -f run_chunks.sh | tr '\n' ' ')]" >> "$LOG"
pgrep -a blender >> "$LOG" 2>&1
pgrep -af run_chunks.sh >> "$LOG" 2>&1
echo "TIMEOUT"
exit 1
