#!/bin/bash
# HOLD 2 driver — ADRI FIRST (Jay focus change 2026-11-06 ~00:34 UTC): Adri, then Kiriko, Qhala PARKED.
# Phases, each in its own Blender-slot claim (fair queueing, one Blender):
#  1. inventory_all.py (Adri + Kiriko only; hold 1 only finished Qhala)
#  2. export_all.py (FIXED prune_shape_keys; hold 1 crashed, zero GLBs; Adri + Kiriko only)
#  3. Adri 301 bake (retarget_top15.py line 22 of run_commands.sh)
#  4. action probe (list actions in the 2 motion blends: v301-adri + v151-kiriko)
#  5a/5b. motion_proof.py per model — Adri then Kiriko (NO Qhala v153 proofs, NO Qhala wiring)
# Claim = BLENDER-LOCK/favorites-source-fix.hold2 + owner; released per phase.
# Log: hold2.log. Writes HOLD2-DONE on full success, HOLD2-BLOCKED on failure.
# Queue-bug fixes (2026-11-05, from Adri 454 walk job):
#  1. PHANTOM DRIVER: this driver never matches a process pattern for the
#     lane — wait_free is marker-based (Blender pid + BLENDER-LOCK markers),
#     so it cannot read a polling shell as a phantom driver. Manual status
#     checks run from hold2_poll.sh (script file), never inline, so no
#     command line carries pattern text like 'run_chunks.sh'.
#  2. FALL-THROUGH: claim() re-checks the slot and verifies the markers
#     read back as ours; run_phase aborts if the claim is not held, so no
#     Blender ever launches after a wait loop ends without a claim.
set -u
WS=~/workspace
FSF=$WS/favorites-source-fix
LOCKDIR=$WS/BLENDER-LOCK
LOG=$FSF/hold2.log
BLENDER="env -u LD_LIBRARY_PATH $WS/blender/blender-5.2.0-linux-x64/blender"
ME="favorites-source-fix.hold2"

log() { echo "$(date -u '+%Y-%m-%d %H:%M:%S') $*" | tee -a "$LOG"; }

others_markers() {
  # Marker files whose content does not start with this process's pid.
  # My own claim writes "$$ <time>" to both $ME and owner; those are mine.
  # Anything else (another job's marker, or a stale marker from a dead
  # driver instance with a different pid) counts as other — fail closed.
  local f content out=""
  for f in "$LOCKDIR"/*; do
    [ -e "$f" ] || continue
    content=$(cat "$f" 2>/dev/null || true)
    case "$content" in
      "$$ "*) ;;
      *) out="$out $(basename "$f")";;
    esac
  done
  echo "$out"
}

wait_free() {
  # Wait until no Blender runs AND no other lock markers exist. Cap 170 min.
  local waited=0
  while true; do
    if ! pgrep -x blender >/dev/null; then
      # Any marker at all (including 'owner') means claimed — except my own.
      local others
      others=$(others_markers)
      if [ -z "$others" ]; then return 0; fi
    fi
    sleep 60; waited=$((waited+1))
    if [ $waited -ge 170 ]; then log "WAIT_TIMEOUT"; return 1; fi
  done
}

claim() {
  # POST-LOOP CLAIM GUARD (queue-bug fix 2026-11-05): wait_free returning 0
  # is not enough — re-check the slot is still free immediately before
  # claiming, and verify the markers read back as ours. Return 1 if not held.
  if pgrep -x blender >/dev/null; then log "CLAIM-REFUSED blender running"; return 1; fi
  local others
  others=$(others_markers)
  if [ -n "$others" ]; then log "CLAIM-REFUSED markers present:$others"; return 1; fi
  echo "$$ $(date -u +%H:%M)" > "$LOCKDIR/$ME"
  echo "$$ $(date -u +%H:%M)" > "$LOCKDIR/owner"
  if ! grep -q "^$$ " "$LOCKDIR/$ME" || ! grep -q "^$$ " "$LOCKDIR/owner"; then
    log "CLAIM-REFUSED read-back mismatch"; return 1
  fi
  log "CLAIM $ME"
  return 0
}

release() {
  rm -f "$LOCKDIR/$ME" "$LOCKDIR/owner"
  log "RELEASE"
}

run_phase() {
  # $1 = phase name, rest = command (run with eval). Claims, runs, releases.
  local name="$1"; shift
  log "PHASE_START $name"
  if ! wait_free; then log "BLOCKED waiting for slot ($name)"; echo BLOCKED > "$FSF/HOLD2-BLOCKED"; return 1; fi
  claim || { log "BLOCKED claim not held ($name)"; echo "BLOCKED claim $name" > "$FSF/HOLD2-BLOCKED"; return 1; }
  # shellcheck disable=SC2086
  eval "$*" >>"$LOG" 2>&1
  local rc=$?
  release
  log "PHASE_END $name rc=$rc"
  if [ $rc -ne 0 ]; then log "BLOCKED phase $name rc=$rc"; echo "BLOCKED $name rc=$rc" > "$FSF/HOLD2-BLOCKED"; return 1; fi
  return 0
}

: > "$LOG"
log "HOLD2 driver start"

# Phase 1a — inventory Kiriko alone (small blend; the 01:18 joint run died rc=137 on Adri
# while track470.py held 2.7 GB — split per-model so one OOM cannot take both)
run_phase inventory-kiriko "$BLENDER --background --python $FSF/audit/inventory_all.py -- --jobs $FSF/jobs-kiriko.json --outdir $FSF/audit" || exit 1
test -f "$FSF/audit/kiriko_inventory.json" || { log "BLOCKED kiriko_inventory.json missing"; echo "BLOCKED kiriko_inventory.json missing" > "$FSF/HOLD2-BLOCKED"; exit 1; }
# Phase 1b — inventory Adri alone (fresh Blender; 355 MB blend)
run_phase inventory-adri "$BLENDER --background --python $FSF/audit/inventory_all.py -- --jobs $FSF/jobs-adri.json --outdir $FSF/audit" || exit 1
test -f "$FSF/audit/adri_inventory.json" || { log "BLOCKED adri_inventory.json missing"; echo "BLOCKED adri_inventory.json missing" > "$FSF/HOLD2-BLOCKED"; exit 1; }

# Phase 2 — Pond-method re-exports, Adri + Kiriko ONLY (fixed script; Qhala PARKED)
# NOTE: Blender segfaults on shutdown AFTER EXPORT_ALL_DONE (rc=139) once the
# artifacts exist — tolerate a non-zero rc when both export JSONs are present.
# Split per-model (2a Adri, 2b Kiriko): the joint run was OOM-killed (rc=137)
# during Kiriko after Adri's heavy export. JSONs are deleted first so stale
# artifacts from an earlier run can never pass the gate.
rm -f "$FSF/exports/adri_export.json" "$FSF/exports/kiriko_export.json"
run_phase export-adri "$BLENDER --background --python $FSF/exports/export_all.py -- --jobs $FSF/jobs-adri.json --outdir $FSF/exports" || log "NOTE export-adri rc!=0 — checking artifacts (post-completion shutdown segfault)"
test -f "$FSF/exports/adri_export.json" || { log "BLOCKED adri_export.json missing"; echo "BLOCKED adri_export.json missing" > "$FSF/HOLD2-BLOCKED"; exit 1; }
run_phase export-kiriko "$BLENDER --background --python $FSF/exports/export_all.py -- --jobs $FSF/jobs-kiriko.json --outdir $FSF/exports" || log "NOTE export-kiriko rc!=0 — checking artifacts (post-completion shutdown segfault)"
test -f "$FSF/exports/kiriko_export.json" || { log "BLOCKED kiriko_export.json missing"; echo "BLOCKED kiriko_export.json missing" > "$FSF/HOLD2-BLOCKED"; exit 1; }
rm -f "$FSF/HOLD2-BLOCKED"
log "export artifacts present — continuing"

# Phase 3 — Adri 301 bake from the original blend
run_phase adri301 "$BLENDER --background $WS/real-model-demo-v2/_adri/Adrii_v5.2.blend --python $WS/models-do-top15/scripts/retarget_top15.py -- --model adri --pose $WS/video-mocap/video301/v301_pose.csv --face $WS/video-mocap/video301/v301_face_blendshapes.csv --hands $WS/video-mocap/video301/v301_hands.csv --mapping $WS/face-tongue-wiring/mappings/adri.json --hide 'Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane' --action RETARGETED_TOP15_v301_adri --out-blend $WS/models-do-top15/out/v301-adri.blend --out-json $WS/models-do-top15/out/v301-adri.json" || exit 1
test -f "$WS/models-do-top15/out/v301-adri.blend" || { log "BLOCKED v301-adri.blend missing"; echo "BLOCKED v301-adri.blend missing" > "$FSF/HOLD2-BLOCKED"; exit 1; }

# Phase 4 — probe action names in the three motion blends
cat > /tmp/hold2_probe_actions.py <<'PYEOF'
import bpy, json, sys
def action_fcurves(a):
    # Blender 5.2 layered actions: Action.fcurves is gone; count via layers.
    try:
        return len(a.fcurves)
    except AttributeError:
        pass
    n = 0
    for layer in getattr(a, 'layers', []):
        for strip in layer.strips:
            cb = getattr(strip, 'channelbag', None)
            if cb is not None:
                n += len(cb.fcurves)
    return n
def action_range(a):
    try:
        return [round(v, 1) for v in a.frame_range]
    except Exception:
        return [0.0, 0.0]
out = {}
for path in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=path)
    out[path] = [{'name': a.name, 'fcurves': action_fcurves(a),
                  'range': action_range(a)} for a in bpy.data.actions]
print('ACTIONS_PROBE', json.dumps(out))
PYEOF
run_phase probe "$BLENDER --background --python /tmp/hold2_probe_actions.py -- $WS/models-do-top15/out/v151-kiriko.blend $WS/models-do-top15/out/v301-adri.blend" || exit 1
grep -q ACTIONS_PROBE "$LOG" || { log "BLOCKED probe output missing"; echo "BLOCKED probe output missing" > "$FSF/HOLD2-BLOCKED"; exit 1; }

log "HOLD2 phases 1-4 done (ADRI-FIRST). Motion proofs (5a Adri, 5b Kiriko) need the probe result first — see ACTIONS_PROBE in hold2.log. Qhala PARKED. Driver pauses here; parent/agent resumes with per-model motion_proof calls."
echo "PHASES-1-4-DONE" > "$FSF/HOLD2-PHASES14-DONE"
