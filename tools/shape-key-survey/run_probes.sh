#!/bin/bash
# Shape-key survey runner v2: wait for a QUIET GAP (no Blender process for
# 60 consecutive seconds), take the lock, run probe batches A/B/C, release.
# Re-checks for a rival Blender before EVERY batch; aborts cleanly if one
# appears (results are written incrementally per file, so partial progress
# is kept). Restores the prior HOLDER.txt on exit.
set -u
WS=~/workspace
BL=~/workspace/blender/blender-5.2.0-linux-x64/blender
LOCK=$WS/BLENDER-LOCK/HOLDER.txt
SURV=$WS/shape-key-survey

blender_running() { pgrep -f "blender -b" >/dev/null 2>&1; }

release_lock() {
  cp /tmp/shapekey_holder_backup.txt "$LOCK" 2>/dev/null || echo "(no backup to restore)"
}

echo "=== shape-key survey runner v2: waiting for a 60s quiet gap (max 45 min)"
tries=0
quiet_streak=0
while true; do
  tries=$((tries+1))
  if [ $tries -gt 270 ]; then
    echo "TIMEOUT: no 60s quiet gap in 45 min; exiting without probing."
    exit 1
  fi
  if blender_running; then
    quiet_streak=0
  else
    quiet_streak=$((quiet_streak+1))
    if [ $quiet_streak -ge 6 ]; then break; fi
  fi
  sleep 10
done
echo "Quiet gap found after ~$((tries*10))s. Taking lock."
cp "$LOCK" /tmp/shapekey_holder_backup.txt 2>/dev/null || true
printf 'holder: shapekey-survey\ntask: Shape-key survey probes (batches A/B/C), short reads only, no saves\nsince: %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$LOCK"

run_batch() {
  local b="$1"
  if blender_running; then
    echo "ABORT batch $b: a rival Blender appeared. Releasing lock."
    release_lock
    exit 2
  fi
  echo "=== batch $b (started $(date -u +%H:%M:%S))"
  "$BL" -b --python "$SURV/probe_shape_keys.py" -- "$SURV/batch_${b}.json" "$SURV/probe_results.json" 2>&1 | grep -E "^(DONE|SKIP|BATCH|Error|Traceback)" | head -40
  echo "=== batch $b done"
}

run_batch a
run_batch b
avail=$(free -m | awk '/^Mem:/{print $7}')
echo "MemAvailable before batch C: ${avail} MB"
if [ "$avail" -lt 1200 ]; then
  echo "Low memory — waiting up to 5 min for headroom before the big files."
  for i in $(seq 1 10); do
    sleep 30
    avail=$(free -m | awk '/^Mem:/{print $7}')
    echo "  retry $i: ${avail} MB available"
    if [ "$avail" -ge 1200 ]; then break; fi
  done
fi
run_batch c

echo "=== restoring HOLDER.txt"
release_lock
echo "=== results summary:"
python3 -c "
import json
r = json.load(open('$SURV/probe_results.json'))
for x in r:
    print(x['model'], '| keys:', x.get('total_keys'), '| meshes:', x.get('meshes_with_keys'), '| arms:', len(x.get('armatures', [])), '| actions:', x.get('actions'), '| err:', x.get('error',''))
"
echo "RUNNER DONE"
