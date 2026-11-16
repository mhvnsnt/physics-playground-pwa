#!/bin/bash
# Retry the 2505 RTMW track through EDQUOT flaps. Fresh start, or --resume from
# rtmw/checkpoint if a partial run got that far. Never restarts from 0 once a
# checkpoint exists. Log goes to /tmp first (workspace writes hit EDQUOT), copied
# to the workspace at the end with retries.
set -u
OUT=/home/hatch/workspace/video-mocap/video2505/rtmw
for attempt in $(seq 1 12); do
  echo "$(date -Iseconds) attempt $attempt" >> /tmp/track2505_attempts.log
  RESUME=""
  if [ -f "$OUT/checkpoint/v2505_rtmw_track.json" ]; then
    RESUME="--resume $OUT/checkpoint"
    echo "$(date -Iseconds) resuming from checkpoint" >> /tmp/track2505_attempts.log
  fi
  cd ~/workspace/video-mocap
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python track_rtmw.py --vid 2505 --mode performance --device cpu --persons 1 --max-frames 262 --out-dir "$OUT" $RESUME > /tmp/track2505_rtmw.log 2>&1
  RC=$?
  echo "$(date -Iseconds) attempt $attempt rc=$RC" >> /tmp/track2505_attempts.log
  if [ $RC -eq 0 ]; then
    echo "$(date -Iseconds) TRACK DONE" >> /tmp/track2505_attempts.log
    for i in 1 2 3 4 5; do cp /tmp/track2505_rtmw.log ~/workspace/video-mocap/video2505/track2505_rtmw.log 2>/dev/null && break; sleep 20; done
    exit 0
  fi
  if grep -q "Disk quota exceeded" /tmp/track2505_rtmw.log; then
    echo "$(date -Iseconds) EDQUOT, waiting 5 min" >> /tmp/track2505_attempts.log
    sleep 300
    continue
  fi
  echo "$(date -Iseconds) NON-QUOTA FAILURE rc=$RC, stopping" >> /tmp/track2505_attempts.log
  for i in 1 2 3 4 5; do cp /tmp/track2505_rtmw.log ~/workspace/video-mocap/video2505/track2505_rtmw.log 2>/dev/null && break; sleep 20; done
  exit $RC
done
echo "$(date -Iseconds) 12 attempts exhausted, all EDQUOT" >> /tmp/track2505_attempts.log
exit 122
