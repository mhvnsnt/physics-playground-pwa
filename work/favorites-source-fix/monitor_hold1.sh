#!/bin/bash
# Hold-1 monitor: waits for watcher1 to finish inventory+exports.
# Quiet by design (previous coordinator died on output drain). Prints ONE line at the end.
W=/home/hatch/workspace/favorites-source-fix
for i in $(seq 1 30); do
  if [ -f "$W/HOLD1-DONE" ]; then
    echo "HOLD1-DONE after ~$((i * 5)) min: $(ls -la $W/exports/*.glb 2>/dev/null | awk '{print $NF, $5}'); inventory=$(ls -la $W/audit/inventory*.json $W/audit/*inventory* 2>/dev/null | head -5)"
    exit 0
  fi
  if [ -f "$W/HOLD1-TIMEOUT" ]; then
    echo "HOLD1-TIMEOUT after ~$((i * 5)) min: blender=$(pgrep -x blender | tr '\n' ' '); lock=$(ls ~/workspace/BLENDER-LOCK/ 2>/dev/null | tr '\n' ' ')"
    exit 1
  fi
  if ! pgrep -f "watcher1.sh" >/dev/null 2>&1; then
    echo "WATCHER1-DEAD after ~$((i * 5)) min (no watcher1.sh process); blender=$(pgrep -x blender | tr '\n' ' '); lock=$(ls ~/workspace/BLENDER-LOCK/ 2>/dev/null | tr '\n' ' ')"
    exit 2
  fi
  sleep 300
done
echo "MONITOR-EXPIRED after ~150 min: HOLD1-DONE not seen; watcher_alive=$(pgrep -f watcher1.sh | tr '\n' ' '); blender=$(pgrep -x blender | tr '\n' ' '); lock=$(ls ~/workspace/BLENDER-LOCK/ 2>/dev/null | tr '\n' ' '); logtail=$(tail -3 $W/watcher1.log | tr '\n' ';')"
exit 3
