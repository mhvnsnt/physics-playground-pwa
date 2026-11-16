#!/bin/bash
# Sample Blender RSS + system memory every 2 s while the fix runs.
# Exits when no blender process remains (or after 15 min).
LOG=~/workspace/adri-deform-work/monitor_fix3.log
echo "$(date '+%F %T') MONITOR-START" >> "$LOG"
for i in $(seq 1 450); do
  B=$(pgrep -x blender | head -1)
  if [ -n "$B" ]; then
    RSS=$(awk '/VmRSS/{print $2}' /proc/$B/status 2>/dev/null)
    echo "$(date '+%T') blender_pid=$B rss_kB=$RSS $(free -m | awk 'NR==2{print "avail_MB="$7" used_MB="$3}')" >> "$LOG"
  else
    echo "$(date '+%T') no-blender $(free -m | awk 'NR==2{print "avail_MB="$7" used_MB="$3}')" >> "$LOG"
  fi
  sleep 2
done
echo "$(date '+%F %T') MONITOR-END" >> "$LOG"
