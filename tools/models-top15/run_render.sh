#!/bin/bash
# models-do-top15 render driver — ONE clip at a time, ONE Blender at a time.
# The caller must hold ~/workspace/BLENDER-LOCK (mkdir; rmdir when done).
# Usage: ./run_render.sh <clip> [start_frame] [end_frame]
#   clip: 151, 295, 333, 301, 034, 386, 341, 027, 070, 098, 029, 354, 111, 136, 139
#   start/end default to the clip's full range (Blender frames = source+1).
# Steps per clip: (1) bake .blend+.json via retarget_top15.py (skipped if the
# out .blend already exists), (2) Cycles PNG sequence via render_clip.py
# (resumes: existing frames skipped), (3) ffmpeg encode to out/v<clip>-<model>.mp4.
# All renders: Cycles, 32 samples, denoised, bright white background, 540x960, 30fps.
set -u
CLIP="${1:?clip required}"
START="${2:-}"; END="${3:-}"
BLENDER=~/workspace/blender/blender-5.2.0-linux-x64/blender
TOP=~/workspace/models-do-top15
SCRIPT=$TOP/scripts/retarget_top15.py
RENDER=$TOP/scripts/render_clip.py
MAP=~/workspace/face-tongue-wiring/mappings
VM=~/workspace/video-mocap
OUT=$TOP/out

# clip -> model | source blend | tex dir | hide list | frame range | face args
# Face args: Pond = --face-axis 0 (measured: jaw X+ opens) + shape map
# (measured: 'Blink' closes the eye, bone blink is dead). Kiriko 151 =
# --face-axis 0 (measured 2026-11-05: axis-0 positive closes lids and
# opens jaw; axis 1 is pure twist). Adri keeps the provisional axis 1
# until her axes are measured the same way.
FACE_ARGS=""
case "$CLIP" in
  301) MODEL=adri; SRC=~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend; TEX=; HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"; MAPF=$MAP/adri.json; FR=523;;
  139) MODEL=adri; SRC=~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend; TEX=; HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"; MAPF=$MAP/adri.json; FR=3715;;
  027) MODEL=adri; SRC=~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend; TEX=; HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"; MAPF=$MAP/adri.json; FR=276;;
  070) MODEL=adri; SRC=~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend; TEX=; HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"; MAPF=$MAP/adri.json; FR=259;;
  098) MODEL=adri; SRC=~/workspace/real-model-demo-v2/_adri/Adrii_v5.2.blend; TEX=; HIDE="Bottom,Bottom.001,Bra,Dress,Top,Pantie,Pastie,Necklace,Plane"; MAPF=$MAP/adri.json; FR=319;;
  386) MODEL=kiriko-original; SRC=~/workspace/all-models-fix/kiriko/kiriko_work.blend; TEX="$HOME/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures"; HIDE="PS Panty Mesh,Mask"; MAPF=$MAP/kiriko-original.json; FR=451;;
  341) MODEL=kiriko-original; SRC=~/workspace/all-models-fix/kiriko/kiriko_work.blend; TEX="$HOME/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures"; HIDE="PS Panty Mesh,Mask"; MAPF=$MAP/kiriko-original.json; FR=1035;;
  151) MODEL=kiriko-original; SRC=~/workspace/all-models-fix/kiriko/kiriko_work.blend; TEX="$HOME/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures"; HIDE="PS Panty Mesh,Mask"; MAPF=$MAP/kiriko-original.json; FR=160; FACE_ARGS="--face-axis 0";;
  111) MODEL=kiriko-original; SRC=~/workspace/all-models-fix/kiriko/kiriko_work.blend; TEX="$HOME/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures"; HIDE="PS Panty Mesh,Mask"; MAPF=$MAP/kiriko-original.json; FR=376;;
  136) MODEL=kiriko-original; SRC=~/workspace/all-models-fix/kiriko/kiriko_work.blend; TEX="$HOME/workspace/real-model-demo-v2/_kiriko/Kiriko blacked/textures"; HIDE="PS Panty Mesh,Mask"; MAPF=$MAP/kiriko-original.json; FR=223;;
  034) MODEL=pond; SRC=~/workspace/pond-boots-work/pond_boots_work.blend; TEX=~/workspace/pond-boots-work/wh-source/intake/textures; HIDE="suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"; MAPF=$MAP/pond.json; FR=292; FACE_ARGS="--face-axis 0 --shape-map $TOP/scripts/shape_maps/pond.json";;
  295) MODEL=pond; SRC=~/workspace/pond-boots-work/pond_boots_work.blend; TEX=~/workspace/pond-boots-work/wh-source/intake/textures; HIDE="suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"; MAPF=$MAP/pond.json; FR=92; FACE_ARGS="--face-axis 0 --shape-map $TOP/scripts/shape_maps/pond.json";;
  333) MODEL=pond; SRC=~/workspace/pond-boots-work/pond_boots_work.blend; TEX=~/workspace/pond-boots-work/wh-source/intake/textures; HIDE="suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"; MAPF=$MAP/pond.json; FR=102; FACE_ARGS="--face-axis 0 --shape-map $TOP/scripts/shape_maps/pond.json";;
  029) MODEL=pond; SRC=~/workspace/pond-boots-work/pond_boots_work.blend; TEX=~/workspace/pond-boots-work/wh-source/intake/textures; HIDE="suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"; MAPF=$MAP/pond.json; FR=265; FACE_ARGS="--face-axis 0 --shape-map $TOP/scripts/shape_maps/pond.json";;
  354) MODEL=pond; SRC=~/workspace/pond-boots-work/pond_boots_work.blend; TEX=~/workspace/pond-boots-work/wh-source/intake/textures; HIDE="suit,boots,gloves,Body_mask.dmx,Body_belt.dmx,Body_google.dmx"; MAPF=$MAP/pond.json; FR=533; FACE_ARGS="--face-axis 0 --shape-map $TOP/scripts/shape_maps/pond.json";;
  *) echo "unknown clip $CLIP"; exit 2;;
esac
SHORT="${MODEL/kiriko-original/kiriko}"
START="${START:-1}"; END="${END:-$FR}"
TAG="v${CLIP}-${SHORT}"
BLEND_OUT="$OUT/${TAG}.blend"
JSON_OUT="$OUT/${TAG}.json"
FRAMES="$OUT/${TAG}/frames"
MP4="$OUT/${TAG}.mp4"

[ -d ~/workspace/BLENDER-LOCK ] || { echo "NO BLENDER LOCK — claim it first (mkdir ~/workspace/BLENDER-LOCK)"; exit 3; }

# --- 1. bake ---
if [ -f "$BLEND_OUT" ] && [ -f "$JSON_OUT" ]; then
  echo "BAKE SKIP: $BLEND_OUT exists"
else
  echo "BAKE $TAG frames 1..$FR"
  "$BLENDER" -t 4 --background "$SRC" --python "$SCRIPT" -- \
    --model "$MODEL" --pose "$VM/video$CLIP/v${CLIP}_pose.csv" \
    --face "$VM/video$CLIP/v${CLIP}_face_blendshapes.csv" \
    --hands "$VM/video$CLIP/v${CLIP}_hands.csv" --mapping "$MAPF" \
    --hide "$HIDE" --action "RETARGETED_TOP15_v${CLIP}_${SHORT}" \
    $FACE_ARGS --out-blend "$BLEND_OUT" --out-json "$JSON_OUT" 2>&1 | tail -3
  [ -f "$BLEND_OUT" ] || { echo "BAKE FAILED for $TAG"; exit 4; }
fi

# --- 2. render (resume by frame existence) ---
echo "RENDER $TAG frames $START..$END"
TEXARG=(); [ -n "$TEX" ] && TEXARG=(--tex-dir "$TEX")
"$BLENDER" -t 4 --background "$BLEND_OUT" --python "$RENDER" -- \
  --model "$MODEL" --out-dir "$FRAMES" --start "$START" --end "$END" \
  --res 540x960 --samples 32 "${TEXARG[@]}" 2>&1 | grep -E "RENDER_PROGRESS|RENDER_DONE|Error|Traceback|hidden_meshes|textures_" | tail -20

# --- 3. encode (only when the full range is present) ---
if [ "$START" = "1" ] && [ "$END" = "$FR" ]; then
  N=$(ls "$FRAMES"/frame_*.png 2>/dev/null | wc -l)
  echo "FRAMES PRESENT: $N / $FR"
  if [ "$N" -ge "$FR" ]; then
    ffmpeg -v error -y -framerate 30 -i "$FRAMES/frame_%04d.png" \
      -c:v libx264 -pix_fmt yuv420p -crf 20 "$MP4" \
      && echo "ENCODED $MP4" && ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$MP4"
  else
    echo "ENCODE SKIP: not all frames present ($N/$FR)"
  fi
fi
echo "DONE $TAG"
