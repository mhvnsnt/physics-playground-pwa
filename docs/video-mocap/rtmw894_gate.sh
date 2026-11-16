#!/bin/bash
# 894 RTMW pilot launcher (gate on memory, then track, then downstream).
# Why gated: at spawn free mem was 174 MB with 4 other RTMW tracks running
# (895, 890, 898, 900) + a Blender render; a prior 894 attempt (PID 45318,
# 02:43-03:06 UTC) died silently ~frame 60 with no outputs under the same
# contention. 895 (150/207, ~12.7 s/f) is minutes from finishing, which
# frees ~1 GB. Gate: launch when free >= 1000 MB, or 60 min elapsed.
# Then: track_rtmw.py --vid 894 --mode performance, then run_rtmw.py --vid 894.
# Logs: ~/workspace/video-mocap/track894_rtmw.log
# Status: ~/workspace/video-mocap/video894/RTMW894_STATUS.txt
cd ~/workspace/video-mocap || exit 1
LOG=~/workspace/video-mocap/track894_rtmw.log
STATUS=~/workspace/video-mocap/video894/RTMW894_STATUS.txt
echo "=== 894 gate started $(date -u) ===" >> "$LOG"
echo "GATED waiting for memory $(date -u)" > "$STATUS"
WAITED=0
while [ "$WAITED" -lt 3600 ]; do
  FREE_MB=$(free -m | awk '/^Mem:/ {print $7}')
  NTRACK=$(pgrep -f "track_rtmw.py" | wc -l)
  echo "gate wait ${WAITED}s free=${FREE_MB}MB tracks=${NTRACK} $(date -u)" >> "$LOG"
  if [ "$FREE_MB" -ge 1000 ]; then break; fi
  sleep 60
  WAITED=$((WAITED + 60))
done
FREE_MB=$(free -m | awk '/^Mem:/ {print $7}')
echo "=== launching 894 track $(date -u) free=${FREE_MB}MB ===" >> "$LOG"
echo "TRACKING launched $(date -u) free=${FREE_MB}MB" > "$STATUS"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
export LD_LIBRARY_PATH=$HOME/workspace/video-mocap/lib
$HOME/workspace/video-mocap/venv/bin/python track_rtmw.py --vid 894 --mode performance >> "$LOG" 2>&1
TRACK_RC=$?
echo "=== track exited rc=$TRACK_RC $(date -u) ===" >> "$LOG"
if [ "$TRACK_RC" -ne 0 ] || [ ! -f ~/workspace/video-mocap/video894/rtmw/v894_pose.csv ]; then
  echo "TRACK FAILED rc=$TRACK_RC $(date -u) free=$(free -m | awk '/^Mem:/ {print $7}')MB tracks=$(pgrep -f track_rtmw.py | wc -l)" > "$STATUS"
  exit "$TRACK_RC"
fi
echo "=== starting run_rtmw.py $(date -u) ===" >> "$LOG"
echo "DOWNSTREAM run_rtmw.py started $(date -u)" > "$STATUS"
$HOME/workspace/video-mocap/venv/bin/python run_rtmw.py --vid 894 >> "$LOG" 2>&1
DOWN_RC=$?
echo "=== run_rtmw exited rc=$DOWN_RC $(date -u) ===" >> "$LOG"
if [ "$DOWN_RC" -eq 0 ]; then
  echo "DONE downstream rc=0 $(date -u)" > "$STATUS"
else
  echo "DOWNSTREAM FAILED rc=$DOWN_RC $(date -u)" > "$STATUS"
fi
exit "$DOWN_RC"
