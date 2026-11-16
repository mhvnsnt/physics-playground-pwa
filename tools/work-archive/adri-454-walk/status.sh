#!/bin/bash
# Queue status for the Adri 454 walk job. Run as a FILE (bash status.sh) so
# this process's command line contains no driver-pattern text — inline
# `pgrep -f run_chunks.sh` polls read as phantom drivers to every waiter.
set -u
W=/home/hatch/workspace/adri-454-walk
echo "=== $(date '+%H:%M:%S') ==="
tail -4 "$W/wait_bake.log" 2>/dev/null
echo "--- markers ---"
ls "$W" 2>/dev/null | grep -E "READY|DONE|TIMEOUT|FAIL|GO|NOGO" || echo "(none)"
echo "--- blender ---"
pgrep -ax blender | head -2 || echo "(no blender)"
echo "--- real driver ---"
pgrep -f "scripts/run_chunks.sh" | head -2 || echo "(no driver)"
echo "--- v151 frames ---"
ls /home/hatch/workspace/models-do-top15/out/v151-kiriko/frames/frame_*.png 2>/dev/null | wc -l
echo "--- hold1 ---"
ls /home/hatch/workspace/favorites-source-fix/ 2>/dev/null | grep -E "HOLD1" || echo "(no HOLD1 marker)"
tail -1 /home/hatch/workspace/favorites-source-fix/watcher1.log 2>/dev/null
echo "--- lock ---"
ls /home/hatch/workspace/BLENDER-LOCK/ 2>/dev/null || echo "(lock dir empty)"
echo "--- qhala ---"
tail -1 /home/hatch/workspace/qhala-life-mocap/run_life.log 2>/dev/null
free -m | awk '/^Mem:/ {print "mem_avail="$7"MB"}'
