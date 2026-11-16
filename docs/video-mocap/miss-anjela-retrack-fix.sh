#!/bin/bash
# Retrack/fix pass for Miss Anjela leftovers. All output to log only.
cd ~/workspace/video-mocap || exit 1
LOG=miss-anjela-retrack-fix.log
exec >> "$LOG" 2>&1
echo "=== retrack-fix started $(date -u +%FT%TZ) ==="
export LD_LIBRARY_PATH=~/workspace/video-mocap/lib
PYBIN=~/workspace/video-mocap/venv/bin/python

# --- 327: discard 0-row outputs + old-file REPORT, retrack the VERIFIED file ---
D=video327
rm -f "$D"/vpose.csv "$D"/vface_mesh.csv "$D"/vface_blendshapes.csv "$D"/veyes_lips.csv "$D"/vhands.csv "$D"/vbody_params.csv
if [ -f "$D/REPORT.md" ]; then mv "$D/REPORT.md" "$D/REPORT-OLD-UNVERIFIED-FILE.md"; fi
if [ -f "$D/video327_motion_notes.json" ]; then mv "$D/video327_motion_notes.json" "$D/video327_motion_notes-OLD-UNVERIFIED-FILE.json"; fi
sed -e "s/v250/v327/g" -e "s/video250/video327/g" video250/track250.py > "$D/track327.py"
# new verified file is VP9 (reads fine); make sure VIDEO points at v327.mp4, not the old h264 copy
grep -n "VIDEO =" "$D/track327.py"
$PYBIN "$D/track327.py" > "$D/track327-retrack.log" 2>&1
echo "327 retrack exit: $?"
for f in pose face_mesh face_blendshapes eyes_lips hands body_params; do
  printf "v327_%s " "$f"; wc -l < "$D/v327_${f}.csv" 2>/dev/null || echo MISSING
done
tail -2 "$D/track327-retrack.log"

# --- 333: rename misnamed outputs (data valid: 102 frames per log) ---
D=video333
for pair in "vpose.csv:v333_pose.csv" "vface_mesh.csv:v333_face_mesh.csv" "vface_blendshapes.csv:v333_face_blendshapes.csv" "veyes_lips.csv:v333_eyes_lips.csv" "vhands.csv:v333_hands.csv" "vbody_params.csv:v333_body_params.csv"; do
  old="${pair%%:*}"; new="${pair##*:}"
  [ -f "$D/$old" ] && mv "$D/$old" "$D/$new" && echo "333 renamed $old -> $new"
done
for f in pose face_mesh face_blendshapes eyes_lips hands body_params; do
  printf "v333_%s " "$f"; wc -l < "$D/v333_${f}.csv" 2>/dev/null || echo MISSING
done

# --- 316 + 320: stage fresh trackers, track ---
for vid in 316 320; do
  D="video${vid}"
  sed -e "s/v250/v${vid}/g" -e "s/video250/video${vid}/g" video250/track250.py > "$D/track${vid}.py"
  for t in face_landmarker.task hand_landmarker.task selfie_segmenter.tflite; do
    [ -f "$D/$t" ] || cp "video250/$t" "$D/$t"
  done
  CODEC=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$D/v${vid}.mp4" 2>/dev/null)
  echo "$vid codec: $CODEC"
  if [ "$CODEC" = "av1" ]; then
    ffmpeg -y -v error -i "$D/v${vid}.mp4" -c:v libx264 -pix_fmt yuv420p "$D/v${vid}-h264.mp4"
    sed -i "s|v${vid}\.mp4|v${vid}-h264.mp4|" "$D/track${vid}.py"
    echo "$vid: tracker pointed at H.264 copy"
  fi
  echo "--- tracking $vid ---"
  $PYBIN "$D/track${vid}.py" > "$D/track${vid}.log" 2>&1
  echo "$vid tracker exit: $?"
  tail -2 "$D/track${vid}.log"
  for f in pose face_mesh face_blendshapes eyes_lips hands body_params; do
    printf "v${vid}_%s " "$f"; wc -l < "$D/v${vid}_${f}.csv" 2>/dev/null || echo MISSING
  done
done

# --- Fix 140-174 progress statuses from disk truth (python, no shell $var bugs) ---
python3 - << 'PY'
import json, os
p = '/home/hatch/workspace/video-mocap/miss-anjela-chunk-140-174-progress.json'
prog = json.load(open(p))
for t in prog['tiles']:
    vid = t['video']
    pose = f'/home/hatch/workspace/video-mocap/video{vid}/v{vid}_pose.csv'
    if os.path.exists(pose) and os.path.getsize(pose) > 100:
        if t['status'] != 'tracked':
            print(f"tile {t['tile']} video {vid}: {t['status']} -> tracked")
            t['status'] = 'tracked'
json.dump(prog, open(p, 'w'), indent=1)
print('progress fixed')
PY
echo "=== retrack-fix ended $(date -u +%FT%TZ) ==="
