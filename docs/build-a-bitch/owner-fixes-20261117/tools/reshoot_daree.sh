#!/bin/bash
# Stream A step 14: re-shoot Da'Ree with v3 GLBs + fixed tools blend.
# HISTORY: Blender 5.2.3 (~/workspace/tools/blender-5/) was DELETED from disk
# between 18:16-18:29 UTC 2026-11-17 (disk cleanup freed ~18G); runs #2/#3
# then aborted on missing libEGL.so.1 (system has no libegl1 package).
# This script now uses Stream C's Blender 5.2.4 (same owner-fixes program)
# with an explicit Xvfb on :98 + DISPLAY=:98 — the pattern the w3s1 lanes
# use successfully right now (their Xvfb is :99; do NOT use :99).
# Attempts, in order (stop on first full success):
#   1. Xvfb :98 + DISPLAY=:98 + Blender 5.2.4 (plain)
#   2. Same + LD_LIBRARY_PATH vendored Mesa EGL (~/workspace/vendor/egl/...)
#   3. Bare -b, no DISPLAY (5.2.3 rendered stills this way for the v3 verify)
# Inputs: v3 walk GLB, v3 hands GLB, /tmp fixed tools blend, daree-tools.json.
# OUT_DIR /tmp/streama-step14/daree-reshoot-v3; video -> daree-reshoot-v3.mp4
# (81f, 1280x720 @24fps). Frames deleted after the mp4 is verified.
set -u
cd ~/workspace/_owner-fixes-20261117/stream-a/ || exit 1
BL=~/workspace/_owner-fixes-20261117/stream-c/blender-5.2.4/blender
HARNESS=~/workspace/_proof-quality-upgrade-20261116/p2/harness/shoot_proof.py
OUT=/tmp/streama-step14/daree-reshoot-v3
EGL_LIB=~/workspace/vendor/egl/usr/lib/x86_64-linux-gnu
mkdir -p "$OUT"
echo "RESHOOT-START $(date -u '+%Y-%m-%dT%H:%M:%SZ') blender=$BL"

run_attempt() {
  # $1 = tag, $2 = mode (xvfb | xvfb-egl | bare); log -> reshoot-blender-<tag>.log
  local tag="$1" mode="$2" log="/tmp/streama-step14/reshoot-blender-$tag.log"
  echo "ATTEMPT $tag mode=$mode $(date -u '+%Y-%m-%dT%H:%M:%SZ')"
  local code=0
  if [ "$mode" = "bare" ]; then
    env -u DISPLAY "$BL" -b --factory-startup -noaudio --python "$HARNESS" -- \
      daree \
      ~/workspace/_owner-fixes-20261117/stream-a/fixed/LAFAN1_walk1_DaRee.v3.glb \
      STUDY_v5_bvh__retarget_noamp \
      /tmp/streama-step14/daree-tools-fixed3.blend \
      ~/workspace/_ceiling-100-20261116/build/w17-rollout/tools/daree-tools.json \
      ~/workspace/_owner-fixes-20261117/stream-a/fixed/hook_hands_DaRee.v3.glb \
      "$OUT" > "$log" 2>&1
    code=$?
  else
    # Explicit Xvfb on :98 (never :99 — the w3s1 Megami lane owns it).
    Xvfb :98 -screen 0 1280x1024x24 -nolisten tcp > /tmp/streama-step14/xvfb-98.log 2>&1 &
    local xpid=$!
    sleep 3
    if [ "$mode" = "xvfb-egl" ]; then
      LD_LIBRARY_PATH="$EGL_LIB${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" DISPLAY=:98 "$BL" -b --factory-startup -noaudio --python "$HARNESS" -- \
        daree \
        ~/workspace/_owner-fixes-20261117/stream-a/fixed/LAFAN1_walk1_DaRee.v3.glb \
        STUDY_v5_bvh__retarget_noamp \
        /tmp/streama-step14/daree-tools-fixed3.blend \
        ~/workspace/_ceiling-100-20261116/build/w17-rollout/tools/daree-tools.json \
        ~/workspace/_owner-fixes-20261117/stream-a/fixed/hook_hands_DaRee.v3.glb \
        "$OUT" > "$log" 2>&1
      code=$?
    else
      DISPLAY=:98 "$BL" -b --factory-startup -noaudio --python "$HARNESS" -- \
        daree \
        ~/workspace/_owner-fixes-20261117/stream-a/fixed/LAFAN1_walk1_DaRee.v3.glb \
        STUDY_v5_bvh__retarget_noamp \
        /tmp/streama-step14/daree-tools-fixed3.blend \
        ~/workspace/_ceiling-100-20261116/build/w17-rollout/tools/daree-tools.json \
        ~/workspace/_owner-fixes-20261117/stream-a/fixed/hook_hands_DaRee.v3.glb \
        "$OUT" > "$log" 2>&1
      code=$?
    fi
    kill "$xpid" 2>/dev/null
  fi
  echo "attempt $tag exit=$code"
  grep -E "PROOF-SHOOT-DONE|Error|Traceback|libEGL|Aborted" "$log" | tail -5
  # Keep the canonical log path pointing at the latest attempt for the caller.
  cp "$log" /tmp/streama-step14/reshoot-blender.log
  return $code
}

SUCCESS=0
for spec in "a:xvfb" "b:xvfb-egl" "c:bare"; do
  tag="${spec%%:*}"; mode="${spec##*:}"
  run_attempt "$tag" "$mode"
  if grep -q "PROOF-SHOOT-DONE" /tmp/streama-step14/reshoot-blender.log; then
    ZEROS=$(find "$OUT/frames" -size 0 -name '*.png' | wc -l)
    echo "attempt $tag: PROOF-SHOOT-DONE, zero-byte frames: $ZEROS"
    if [ "$ZEROS" -eq 0 ]; then SUCCESS=1; break; fi
    echo "attempt $tag: zero-byte frames present (quota flicker) — trying next mode"
  else
    echo "attempt $tag: no PROOF-SHOOT-DONE — trying next mode"
  fi
done

if [ "$SUCCESS" -ne 1 ]; then
  echo "RESHOOT-FAILED (no attempt produced PROOF-SHOOT-DONE with 0 zero-byte frames)"
  exit 1
fi
ffmpeg -y -v error -framerate 24 -i "$OUT/frames/f%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 \
  /tmp/streama-step14/daree-reshoot-v3.mp4
FFEXIT=$?
echo "ffmpeg exit=$FFEXIT"
if [ "$FFEXIT" -ne 0 ]; then
  echo "RESHOOT-FAILED (ffmpeg exit $FFEXIT)"
  exit 3
fi
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of default=nw=1 /tmp/streama-step14/daree-reshoot-v3.mp4
sha256sum /tmp/streama-step14/daree-reshoot-v3.mp4
ls -la /tmp/streama-step14/daree-reshoot-v3.mp4
echo "RESHOOT-DONE"
