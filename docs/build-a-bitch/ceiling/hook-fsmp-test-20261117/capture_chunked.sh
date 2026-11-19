#!/bin/bash
# capture_chunked.sh — chunked 4-cam hook capture (resumable, failure-visible).
#
# WHY CHUNKED: the single-shot 0-391 capture dies after ~18-24 frames
# (~10 min) in this VM (renderer/page dies under the screenshot load; no
# kernel OOM — dmesg clean). The wrapper's `| tail -5` masked the nonzero
# exits, so full died at f24 and wide at f18 while the chain silently
# advanced. This driver runs 30-frame chunks with a FRESH browser per chunk,
# logs the FULL output of every chunk (no tail masking), retries a chunk up
# to 3 times (each retry resumes from the frames already on disk — the
# capture script skips PNGs >20 KB), and assembles the video only when all
# 391 frames exist. It never runs two captures at once (port 8997).
#
# Usage: bash capture_chunked.sh [cam ...]
#   default cams: full wide face tongue (in that order)
#   A cam can be re-run to fill gaps: bash capture_chunked.sh full
# Resume: re-running the script skips finished chunks (all 30 frames exist).
# Log: capture_chunked.log in this dir. Per-chunk logs: logs-chunked/.
#
# DO NOT run while another capture_hook.py is running (same port 8997).
# Check first: ps aux | grep '[c]apture_hook.py'
set -u
cd "$(dirname "$0")"
LOG=capture_chunked.log
mkdir -p logs-chunked
CHUNK=30
TOTAL=391
CAMS="${*:-full wide face tongue}"

log() { echo "$(date +%H:%M:%S) $*" | tee -a "$LOG"; }

for CAM in $CAMS; do
  log "=== CAM $CAM ==="
  START=0
  while [ "$START" -lt "$TOTAL" ]; do
    END=$((START + CHUNK))
    [ "$END" -gt "$TOTAL" ] && END=$TOTAL
    # Skip the chunk if all its frames already exist and are >20 KB.
    DONE=1
    for ((i=START; i<END; i++)); do
      F=$(printf 'frames-%s/f%04d.png' "$CAM" "$i")
      if [ ! -s "$F" ] || [ "$(stat -c%s "$F" 2>/dev/null || echo 0)" -le 20000 ]; then DONE=0; break; fi
    done
    if [ "$DONE" = 1 ]; then log "cam $CAM frames $START-$((END-1)): already complete, skipping"; START=$END; continue; fi
    ATTEMPT=0; OK=0
    while [ "$ATTEMPT" -lt 3 ] && [ "$OK" = 0 ]; do
      ATTEMPT=$((ATTEMPT+1))
      log "cam $CAM frames $START-$((END-1)) attempt $ATTEMPT"
      HOOK_CAM="$CAM" HOOK_TAG="$CAM" python3 capture_hook.py "$START" "$END" > "logs-chunked/${CAM}-${START}-${END}-a${ATTEMPT}.log" 2>&1
      RC=$?
      tail -3 "logs-chunked/${CAM}-${START}-${END}-a${ATTEMPT}.log" | tee -a "$LOG"
      if [ "$RC" = 0 ]; then OK=1; log "cam $CAM frames $START-$((END-1)): OK (rc 0)"; else log "cam $CAM frames $START-$((END-1)): FAILED rc=$RC (attempt $ATTEMPT)"; sleep 5; fi
    done
    if [ "$OK" = 0 ]; then log "cam $CAM frames $START-$((END-1)): FAILED after 3 attempts — recorded, moving on (re-run the script to retry)"; fi
    START=$END
  done
  # Assemble the video if all frames exist (capture_hook.py does this at the
  # end of an invocation when complete; run a 0-0 no-op pass to trigger it if
  # the last chunk already assembled it, this is a harmless re-check).
  MISSING=$(python3 -c "
import os
m=[i for i in range($TOTAL) if not (os.path.exists('frames-$CAM/f%04d.png'%i) and os.path.getsize('frames-$CAM/f%04d.png'%i)>20000)]
print(len(m))")
  log "cam $CAM: missing frames: $MISSING"
  if [ "$MISSING" = 0 ]; then
    if [ -s "hook-fsmp-adri-20261117-$CAM.mp4" ]; then
      log "cam $CAM: video exists: hook-fsmp-adri-20261117-$CAM.mp4 ($(stat -c%s "hook-fsmp-adri-20261117-$CAM.mp4") bytes)"
    else
      log "cam $CAM: all frames present but no video — assembling"
      ffmpeg -y -framerate 30 -i "frames-$CAM/f%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 "hook-fsmp-adri-20261117-$CAM.mp4" >> "$LOG" 2>&1
      log "cam $CAM: video rc=$? size=$(stat -c%s "hook-fsmp-adri-20261117-$CAM.mp4" 2>/dev/null || echo MISSING)"
    fi
    ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,r_frame_rate,codec_name -of json "hook-fsmp-adri-20261117-$CAM.mp4" 2>/dev/null | tee -a "$LOG"
  fi
done
log "CHUNKED CAPTURE DONE"
ls -la hook-fsmp-adri-20261117-*.mp4 measures-*.json 2>/dev/null | tee -a "$LOG"
