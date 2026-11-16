#!/bin/bash
# Favorites source-fix — HOLD 1 watcher: inventory + Pond-method re-exports.
# Polls every 10 s for a genuinely free Blender slot (no blender process AND
# no run_chunks.sh driver AND no BLENDER-LOCK marker). Claims the lock, runs
# inventory_all.py then export_all.py, diagnoses the exported GLBs, releases.
# Deadline: 3 h. Never force-kills another render. Never touches originals.
set -u
W=/home/hatch/workspace/favorites-source-fix
LOG="$W/watcher1.log"
LOCK=/home/hatch/workspace/BLENDER-LOCK
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
log() { echo "$(date '+%F %T') $*" >> "$LOG"; echo "$(date '+%F %T') $*"; }
log "WATCHER1 START deadline +3h"
START=$(date +%s)
for i in $(seq 1 1080); do
  B=$(pgrep -x blender | tr '\n' ' ')
  # NOTE (2026-11-05): match "scripts/run_chunks.sh", NOT bare
  # "run_chunks.sh" — inline poll commands from other agents contain the
  # bare string in their own command lines and read as phantom drivers
  # (this blocked the queue after v151 finished at 14:10 UTC). The real
  # driver always runs as ./scripts/run_chunks.sh.
  D=$(pgrep -f "scripts/run_chunks.sh" | tr '\n' ' ')
  MARKERS=$(ls "$LOCK" 2>/dev/null | grep -v "^\s*$" | tr '\n' ' ')
  if [ -z "$B" ] && [ -z "$D" ] && [ -z "$MARKERS" ]; then
    echo "favorites-source-fix hold1 pid=$$ started=$(date '+%F %T')" > "$LOCK/favorites-source-fix.hold1"
    log "SLOT FREE after $(( ($(date +%s) - START) / 60 )) min — claimed lock, running inventory"
    "$BLENDER" -b --background --python "$W/audit/inventory_all.py" -- \
      --jobs "$W/jobs.json" --outdir "$W/audit" > "$W/inventory.log" 2>&1
    log "INVENTORY exit=$? (see inventory.log)"
    tail -5 "$W/inventory.log" >> "$LOG"
    "$BLENDER" -b --background --python "$W/exports/export_all.py" -- \
      --jobs "$W/jobs.json" --outdir "$W/exports" > "$W/export.log" 2>&1
    log "EXPORT exit=$? (see export.log)"
    tail -8 "$W/export.log" >> "$LOG"
    for g in "$W/exports/"*.glb; do
      [ -f "$g" ] || continue
      python3 "$W/audit/diagnose_glb.py" "$g" > "$W/exports/$(basename "$g" .glb)_diag.json" 2>>"$LOG"
      log "DIAGNOSED $g bytes=$(stat -c%s "$g")"
    done
    rm -f "$LOCK/favorites-source-fix.hold1"
    log "HOLD1 DONE — lock released"
    echo "DONE" > "$W/HOLD1-DONE"
    exit 0
  fi
  if [ $((i % 30)) -eq 0 ]; then
    log "check $i: BUSY blender=[$B] driver=[$D] lock_markers=[$MARKERS]"
  fi
  if [ $(( $(date +%s) - START )) -gt 10800 ]; then
    log "TIMEOUT after 3h — blender=[$B] driver=[$D] lock_markers=[$MARKERS]"
    pgrep -a blender >> "$LOG" 2>&1
    echo "TIMEOUT" > "$W/HOLD1-TIMEOUT"
    exit 1
  fi
  sleep 10
done
