#!/bin/bash
# Watcher for video 894 RTMW track (PID 45318, started 2026-11-08 02:43 UTC).
# Detached (setsid/nohup) so it survives agent/runtime restarts.
# On track exit: verify staged outputs landed in video894/rtmw/ (hand-copy
# anything the track script's own retry-copy missed), then run step 2
# (run_rtmw.py --vid 894: clean, face-crop recover, regions, overlay, gate).
# Writes progress + final status to RTMW894_WATCHER.log / RTMW894_STATUS.txt
# next to this script's target dir. NEVER touches video897 or video903.
# Created by the 894 pilot re-spawn agent, 2026-11-08 ~03:00 UTC.
set -u
D="$HOME/workspace/video-mocap"
VID=894
PID=45318
TMPD="/tmp/rtmw_out_894_performance"
OUT="$D/video$VID/rtmw"
LOG="$D/video$VID/RTMW894_WATCHER.log"
STATUS="$D/video$VID/RTMW894_STATUS.txt"
{
echo "=== watcher started $(date -u) UTC, watching track PID $PID ==="
while kill -0 $PID 2>/dev/null; do sleep 300; done
echo "=== track PID $PID exited $(date -u) UTC ==="
echo "--- tail of track log ---"
tail -25 /tmp/rtmw894_track.log 2>&1 || echo "(track log gone)"
echo "--- staged dir ---"
ls -la "$TMPD" 2>&1
echo "--- rtmw out dir ---"
ls -la "$OUT" 2>&1
# Hand-copy anything staged but not landed (quota-safe: copy one at a time,
# retry each up to 30x with 60s sleeps, same policy as track script).
if [ -d "$TMPD" ]; then
  for src in "$TMPD"/*; do
    [ -f "$src" ] || continue
    name=$(basename "$src")
    dst="$OUT/$name"
    if [ -f "$dst" ] && cmp -s "$src" "$dst"; then
      echo "already landed: $name"
      continue
    fi
    ok=0
    for a in $(seq 1 30); do
      if cp "$src" "$dst" 2>/dev/null; then ok=1; break; fi
      echo "hand-copy $name attempt $a/30 failed $(date -u); retry in 60s"
      sleep 60
    done
    if [ "$ok" = 1 ]; then echo "hand-copied: $name"; else echo "HAND-COPY FAILED: $name"; fi
  done
fi
echo "=== starting step 2: run_rtmw.py --vid 894 $(date -u) UTC ==="
export LD_LIBRARY_PATH="$D/lib"
"$D/venv/bin/python" "$D/run_rtmw.py" --vid $VID >> "$LOG" 2>&1
echo "=== run_rtmw.py exited rc=$? $(date -u) UTC ==="
ls -la "$OUT" 2>&1
if [ -f "$OUT/v894_gate_v2.json" ]; then
  echo "--- gate json ---"
  cat "$OUT/v894_gate_v2.json"
fi
echo "WATCHER DONE $(date -u) UTC rc=$?" >> "$STATUS"
echo "track log tail + downstream log are in $LOG"
} >> "$LOG" 2>&1
echo "watcher finished $(date -u) UTC" >> "$STATUS"
