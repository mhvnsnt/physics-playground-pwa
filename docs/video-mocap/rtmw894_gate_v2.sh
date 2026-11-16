#!/bin/bash
# 894 RTMW pilot launcher v2 — THE ONE relaunch (run 1 died ~03:49 UTC).
# Run 1 (PID 13257, launched 03:45:48 at free=1156MB) died silently before
# frame 30, no traceback, no outputs; 898 + 890 died in the same window,
# 895 survived. This v2 gate waits for video 900 (PID 11913, 210/253, done
# ~04:24 UTC) to finish, then launches when free >= 1500 MB (timeout 45 min
# from gate start, then launch anyway — do not wait forever).
# The gate itself runs under setsid so an exec-session reap cannot take it
# with the track (v1 gate died with run 1 and never recorded the exit).
# Logs: run 2 log is track894_rtmw_run2.log (run 1 log kept intact).
# Status: ~/workspace/video-mocap/video894/RTMW894_STATUS.txt
cd ~/workspace/video-mocap || exit 1
LOG=~/workspace/video-mocap/track894_rtmw_run2.log
STATUS=~/workspace/video-mocap/video894/RTMW894_STATUS.txt
echo "=== 894 gate v2 (ONE relaunch) started $(date -u) ===" >> "$LOG"
echo "GATED-RELAUNCH waiting for 900 to finish $(date -u)" > "$STATUS"
WAITED=0
while [ "$WAITED" -lt 2700 ]; do
  FREE_MB=$(free -m | awk '/^Mem:/ {print $7}')
  if ! kill -0 11913 2>/dev/null; then echo "gate v2: 900 PID 11913 gone at ${WAITED}s free=${FREE_MB}MB $(date -u)" >> "$LOG"; break; fi
  echo "gate v2 wait ${WAITED}s free=${FREE_MB}MB 900-alive $(date -u)" >> "$LOG"
  if [ "$FREE_MB" -ge 1500 ]; then echo "gate v2: free threshold hit ${FREE_MB}MB $(date -u)" >> "$LOG"; break; fi
  sleep 60
  WAITED=$((WAITED + 60))
done
FREE_MB=$(free -m | awk '/^Mem:/ {print $7}')
echo "=== launching 894 track run 2 $(date -u) free=${FREE_MB}MB ===" >> "$LOG"
echo "TRACKING run2 launched $(date -u) free=${FREE_MB}MB" > "$STATUS"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2
export LD_LIBRARY_PATH=$HOME/workspace/video-mocap/lib
$HOME/workspace/video-mocap/venv/bin/python track_rtmw.py --vid 894 --mode performance >> "$LOG" 2>&1
TRACK_RC=$?
echo "=== track run 2 exited rc=$TRACK_RC $(date -u) ===" >> "$LOG"
if [ "$TRACK_RC" -ne 0 ] || [ ! -f ~/workspace/video-mocap/video894/rtmw/v894_pose.csv ]; then
  echo "TRACK RUN2 FAILED rc=$TRACK_RC $(date -u) free=$(free -m | awk '/^Mem:/ {print $7}')MB" > "$STATUS"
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
