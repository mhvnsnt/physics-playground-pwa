#!/bin/bash
# 2505 RTMW proof: wait for the single CPU track slot, claim it, run the track.
# Polls every 600s. Never touches 2504/894/507/Blender.
set -u
LOG=~/workspace/video-mocap/video2505/wait-track-2505.log
STATUS=~/workspace/video-mocap/video2505/PROOF-STATUS.md
CLAIM=~/workspace/video-mocap/CPU-TRACK-CLAIM.txt
echo "$(date -Iseconds) waiter started pid $$" | tee -a "$LOG"
while true; do
  if ps aux | grep '[t]rack_rtmw.py' >/dev/null; then
    echo "$(date -Iseconds) still busy: $(ps aux | grep '[t]rack_rtmw.py' | awk '{print $2, $11, $12, $13, $14, $15, $16}')" >> "$LOG"
    sleep 600
    continue
  fi
  if [ -e "$CLAIM" ]; then
    echo "$(date -Iseconds) claim file exists, waiting: $(cat "$CLAIM" 2>/dev/null | head -3 | tr '\n' ' ')" >> "$LOG"
    sleep 600
    continue
  fi
  break
done
echo "2505" > "$CLAIM"
echo "pid: $$" >> "$CLAIM"
echo "claimed: $(date -Iseconds)" >> "$CLAIM"
echo "track: performance cpu persons=1 max-frames=262 out-dir video2505/rtmw" >> "$CLAIM"
echo "$(date -Iseconds) SLOT FREE — claimed, starting track" | tee -a "$LOG"
cat > "$STATUS" <<EOF
# 2505 RTMW proof — status

- **Status: CLAIMED + TRACKING** ($(date -Iseconds))
- Slot freed (2504 done / no track_rtmw.py running, no prior claim). Claim file written.
- Track: performance / cpu / 1 person / 262 frames, out-dir video2505/rtmw
- Log: wait-track-2505.log + track2505_rtmw.log in this folder
EOF
# RAM check: wait if under ~300 MB available
while true; do
  AVAIL=$(grep MemAvailable /proc/meminfo | awk '{print $2}')
  if [ "$AVAIL" -ge 300000 ]; then break; fi
  echo "$(date -Iseconds) low RAM ${AVAIL}kB, waiting" >> "$LOG"
  sleep 300
done
cd ~/workspace/video-mocap
LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python track_rtmw.py --vid 2505 --mode performance --device cpu --persons 1 --max-frames 262 --out-dir /home/hatch/workspace/video-mocap/video2505/rtmw 2>&1 | tee ~/workspace/video-mocap/video2505/track2505_rtmw.log
RC=${PIPESTATUS[0]}
echo "$(date -Iseconds) track exited rc=$RC" | tee -a "$LOG"
cat > "$STATUS" <<EOF
# 2505 RTMW proof — status

- **Status: TRACK DONE (rc=$RC)** ($(date -Iseconds)) — driver + viewer next, claim file STILL HELD until driver+viewer done
- Track log: track2505_rtmw.log in this folder
EOF
exit $RC
