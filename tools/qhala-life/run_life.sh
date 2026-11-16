#!/bin/bash
# Qhala real life clip (video 153 retarget) — sequenced driver.
# Phase A: wait for a genuinely free Blender window (no blender process AND no
# run_chunks.sh driver, sustained over 2 consecutive 5-min checks), claim the
# lock, render 3 front test stills, then WAIT for the GO file before rendering.
# Phase B (after GO): chunked front render 1561-1800, chunked back render,
# encode both mp4s @30fps, release lock, write DONE marker.
# Deadline: 3h for the slot. GO wait: 60 min. Never force-kill another render.
set -u
W=~/workspace/qhala-life-mocap
LOG="$W/run_life.log"
BLEND=~/workspace/models-do-top15/qhala-lane/v153_qhala.blend
FRONT_PY=~/workspace/models-do-top15/qhala-lane/render_seq_qhala.py
BACK_PY="$W/render_seq_qhala_back.py"
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
LOCK=~/workspace/BLENDER-LOCK
START=1561; END=1800; CHUNK=40

log() { echo "$(date '+%F %T') $*" >> "$LOG"; }
log "RUN-START post-restart-relaunch deadline slot +2h (first wait 12:06-13:03 lost to VM restart)"

# --- wait for free window ---
FREE_COUNT=0
for i in $(seq 1 24); do
  B=$(pgrep -x blender | tr '\n' ' ')
  D=$(pgrep -f "run_chunks.sh" | tr '\n' ' ')
  if [ -z "$B" ] && [ -z "$D" ]; then
    FREE_COUNT=$((FREE_COUNT + 1))
    log "check $i: FREE ($FREE_COUNT/2)"
    if [ "$FREE_COUNT" -ge 2 ]; then break; fi
  else
    FREE_COUNT=0
    log "check $i: BUSY blender=[$B] driver=[$D] load=$(uptime | awk -F'load average: ' '{print $2}')"
  fi
  if [ "$i" -eq 36 ]; then
    log "TIMEOUT after 3h — blender=[$(pgrep -x blender | tr '\n' ' ')] driver=[$(pgrep -f run_chunks.sh | tr '\n' ' ')]"
    pgrep -a blender >> "$LOG" 2>&1
    echo "TIMEOUT" > "$W/SLOT-TIMEOUT"
    exit 1
  fi
  sleep 300
done

# --- claim lock (mkdir-based; the DIR is the lock, created 09:52 by the v151 job) ---
if mkdir "$LOCK" 2>/dev/null; then
  echo "qhala-life-mocap pid=$$ started=$(date '+%F %T')" > "$LOCK/owner"
  log "LOCK claimed"
elif [ ! -f "$LOCK/owner" ]; then
  # lock dir exists but no owner record: stale (holder died in a VM restart).
  # Only reached when no Blender/driver runs (FREE check), so removal is safe.
  log "LOCK dir exists but no owner file — treating as stale, clearing and claiming"
  if rmdir "$LOCK" 2>/dev/null && mkdir "$LOCK"; then
    echo "qhala-life-mocap pid=$$ started=$(date '+%F %T') (stale lock cleared)" > "$LOCK/owner"
    log "LOCK claimed after clearing stale dir"
  else
    log "LOCK claim failed after stale clear"
    echo "LOCK-BLOCKED" > "$W/SLOT-BLOCKED"
    exit 2
  fi
else
  HOLDER=$(cat "$LOCK/owner" 2>/dev/null | head -1)
  log "LOCK held: $HOLDER — not stomping, exiting to re-queue"
  echo "LOCK-BLOCKED $HOLDER" > "$W/SLOT-BLOCKED"
  exit 2
fi

# --- Phase A: test stills (front, 3 frames) ---
mkdir -p "$W/test-stills"
for F in 1561 1680 1800; do
  log "TEST-STILL frame $F start"
  "$BLENDER" -t 4 --background "$BLEND" --python "$FRONT_PY" -- "$BLEND" "$W/test-stills" "$F" "$F" >> "$LOG" 2>&1
  # render_seq names output frame_%04d.png inside outdir
  if [ -f "$W/test-stills/frame_$(printf %04d $F).png" ]; then
    log "TEST-STILL frame $F OK"
  else
    log "TEST-STILL frame $F MISSING — see log"
  fi
done
echo "TEST-READY $(date '+%F %T')" > "$W/TEST-READY"
log "TEST-READY — waiting for GO file (60 min max)"

# --- wait for GO ---
for i in $(seq 1 12); do
  [ -f "$W/GO-RENDER" ] && break
  sleep 300
done
if [ ! -f "$W/GO-RENDER" ]; then
  log "NO-GO after 60 min — releasing lock, exiting"
  rm -f "$LOCK/owner"; rmdir "$LOCK" 2>/dev/null
  echo "NO-GO" > "$W/RENDER-NOGO"
  exit 3
fi
log "GO received — Phase B render"

# --- Phase B: chunked front then back ---
S=$START
while [ "$S" -le "$END" ]; do
  E=$(( S + CHUNK - 1 )); [ "$E" -gt "$END" ] && E=$END
  log "FRONT chunk $S..$E start"
  "$BLENDER" -t 4 --background "$BLEND" --python "$FRONT_PY" -- "$BLEND" "$W/frames-front" "$S" "$E" >> "$LOG" 2>&1
  log "FRONT chunk $S..$E done count=$(ls "$W/frames-front"/frame_*.png 2>/dev/null | wc -l)"
  S=$(( E + 1 ))
done
S=$START
while [ "$S" -le "$END" ]; do
  E=$(( S + CHUNK - 1 )); [ "$E" -gt "$END" ] && E=$END
  log "BACK chunk $S..$E start"
  "$BLENDER" -t 4 --background "$BLEND" --python "$BACK_PY" -- "$BLEND" "$W/frames-back" "$S" "$E" >> "$LOG" 2>&1
  log "BACK chunk $S..$E done count=$(ls "$W/frames-back"/frame_*.png 2>/dev/null | wc -l)"
  S=$(( E + 1 ))
done

# --- encode ---
ffmpeg -y -v error -framerate 30 -start_number 1561 -i "$W/frames-front/frame_%04d.png" -c:v libx264 -pix_fmt yuv420p "$W/qhala_life_153_front.mp4" >> "$LOG" 2>&1
ffmpeg -y -v error -framerate 30 -start_number 1561 -i "$W/frames-back/frame_%04d.png" -c:v libx264 -pix_fmt yuv420p "$W/qhala_life_153_back.mp4" >> "$LOG" 2>&1
log "ENCODE done front=$(ls -lh "$W/qhala_life_153_front.mp4" 2>/dev/null) back=$(ls -lh "$W/qhala_life_153_back.mp4" 2>/dev/null)"
ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 "$W/qhala_life_153_front.mp4" >> "$LOG" 2>&1
ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 "$W/qhala_life_153_back.mp4" >> "$LOG" 2>&1
echo "RENDER-DONE $(date '+%F %T')" > "$W/RENDER-DONE"
rm -f "$LOCK/owner"; rmdir "$LOCK" 2>/dev/null
log "RUN-DONE lock released"
