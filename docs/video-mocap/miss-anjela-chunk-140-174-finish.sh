#!/bin/bash
# Takeover driver for Miss Anjela chunk 140-174 remainder (after daemon restart killed the worker).
# All output to log; tracker/download output redirected, never streamed to caller.
cd ~/workspace/video-mocap || exit 1
LOG=miss-anjela-chunk-140-174-finish.log
exec >> "$LOG" 2>&1
echo "=== 140-174 finish run started $(date -u +%FT%TZ) ==="
export LD_LIBRARY_PATH=~/workspace/video-mocap/lib
PYBIN=~/workspace/video-mocap/venv/bin/python

track_one() {
  # $1 = video number; assumes trackNNN.py + .task files staged in folder
  D="video$1"
  if [ -s "$D/v$1_pose.csv" ]; then echo "$1 already has pose CSV, skipping track"; return 0; fi
  # AV1 cannot be read by OpenCV here: point the tracker at the H.264 copy if present/needed
  CODEC=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$D/v$1.mp4" 2>/dev/null)
  if [ "$CODEC" = "av1" ]; then
    if [ ! -f "$D/v$1-h264.mp4" ]; then
      ffmpeg -y -v error -i "$D/v$1.mp4" -c:v libx264 -pix_fmt yuv420p "$D/v$1-h264.mp4"
      echo "$1: AV1 -> H.264 copy made for tracking"
    fi
    sed -i "s|v$1\.mp4|v$1-h264.mp4|" "$D/track$1.py"
    echo "$1: tracker pointed at H.264 copy"
  fi
  echo "--- tracking $1 ---"
  $PYBIN "$D/track$1.py" > "$D/track$1.log" 2>&1
  echo "$1 tracker exit: $?"
  tail -3 "$D/track$1.log"
  for f in pose face_mesh face_blendshapes eyes_lips hands body_params; do
    printf "v%s_%s " "$1" "$f"; wc -l < "$D/v$1_$f.csv" 2>/dev/null || echo MISSING
  done
}

stage_tracker() {
  # $1 = video number; copy template + task files if missing
  D="video$1"
  if [ ! -f "$D/track$1.py" ]; then
    sed -e "s/v250/v$1/g" -e "s/video250/video$1/g" video250/track250.py > "$D/track$1.py"
    echo "staged track$1.py"
  fi
  for t in face_landmarker.task hand_landmarker.task selfie_segmenter.tflite; do
    [ -f "$D/$t" ] || cp "video250/$t" "$D/$t" 2>/dev/null || cp "video292/$t" "$D/$t" 2>/dev/null || echo "WARN: could not stage $t for $1"
  done
}

# --- 1. Tile 144 / video 325: downloaded + staged, needs tracking ---
track_one 325

# --- 2. Tile 146 / video 327: VERIFY identity before tracking ---
# CLAIM says reel 1469181188396755; INFO.txt says reel 2202628880599143. Re-download the
# claimed reel to /tmp and hash-compare. Only track the file if it matches the claim.
D=video327
if [ ! -s "$D/v327_pose.csv" ]; then
  python3 -m yt_dlp -o /tmp/v327_verify.mp4 "https://www.facebook.com/reel/1469181188396755/" > /tmp/v327_verify.log 2>&1
  if [ -s /tmp/v327_verify.mp4 ]; then
    H1=$(sha256sum /tmp/v327_verify.mp4 | cut -d' ' -f1)
    H2=$(sha256sum "$D/v327.mp4" | cut -d' ' -f1)
    echo "327 verify: claimed-reel hash=$H1 existing-file hash=$H2"
    if [ "$H1" = "$H2" ]; then
      echo "327 VERIFIED: existing file matches claimed reel 1469181188396755; INFO.txt reel was erroneous" > "$D/VERIFY-327.txt"
      rm -f /tmp/v327_verify.mp4
      track_one 327
    else
      mv "$D/v327.mp4" "$D/v327-UNVERIFIED-INFO-REEL.mp4"
      mv /tmp/v327_verify.mp4 "$D/v327.mp4"
      [ -f "$D/v327-h264.mp4" ] && mv "$D/v327-h264.mp4" "$D/v327-h264-UNVERIFIED.mp4"
      echo "327 REPLACED: existing file did NOT match claimed reel; replaced with fresh download of 1469181188396755" > "$D/VERIFY-327.txt"
      track_one 327
    fi
  else
    echo "327 UNVERIFIED: re-download of claimed reel failed; existing file quarantined, NOT tracked" > "$D/VERIFY-327.txt"
    mv "$D/v327.mp4" "$D/v327-UNVERIFIED.mp4"
    tail -5 /tmp/v327_verify.log >> "$D/VERIFY-327.txt"
  fi
fi

# --- 3. Tiles 147-174: download + stage + track, in order ---
python3 - << 'PY'
import json, subprocess, os
items = json.load(open('/home/hatch/workspace/video-mocap/miss-anjela-chunk-140-174-revised.json'))
todo = [it for it in items if it[0] >= 147]
prog_path = '/home/hatch/workspace/video-mocap/miss-anjela-chunk-140-174-progress.json'
try:
    prog = json.load(open(prog_path))
    done = {t['tile'] for t in prog.get('tiles', [])}
except Exception:
    prog = {'chunk': '140-174', 'tiles': []}; done = set()
for tile, reel, vid in todo:
    if tile in done:
        print(f'tile {tile} already in progress, skipping', flush=True); continue
    d = f'/home/hatch/workspace/video-mocap/video{vid}'
    os.makedirs(d, exist_ok=True)
    with open(f'{d}/CLAIM.txt', 'w') as f:
        f.write(f'Claimed by Miss Anjela tiles 38-174 batch, chunk 140-174 (takeover): tile {tile} = reel {reel}, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.\n')
    mp4 = f'{d}/v{vid}.mp4'
    ok = os.path.exists(mp4) and os.path.getsize(mp4) > 0
    err = ''
    if not ok:
        for url in (f'https://www.facebook.com/reel/{reel}/', f'https://m.facebook.com/watch/?v={reel}/'):
            r = subprocess.run(['python3', '-m', 'yt_dlp', '-o', mp4, url],
                               capture_output=True, text=True, timeout=600)
            if r.returncode == 0 and os.path.exists(mp4) and os.path.getsize(mp4) > 0:
                ok = True; break
            err = (r.stderr or r.stdout or '')[-300:]
    if not ok:
        with open(f'{d}/FAILED.md', 'w') as f:
            f.write(f'# Video {vid} FAILED\n\n- Tile: {tile}\n- Reel ID: {reel}\n- Canonical: https://www.facebook.com/reel/{reel}/\n- Error: {err}\n')
        prog['tiles'].append({'tile': tile, 'reel': reel, 'video': vid, 'status': 'failed', 'error': err})
        json.dump(prog, open(prog_path, 'w'), indent=1)
        print(f'tile {tile} video {vid}: FAILED', flush=True)
        continue
    # stage + track via shell helper semantics replicated here
    print(f'tile {tile} video {vid}: downloaded, staging+tracking', flush=True)
    prog['tiles'].append({'tile': tile, 'reel': reel, 'video': vid, 'status': 'downloaded-tracking'})
    json.dump(prog, open(prog_path, 'w'), indent=1)
PY
# tracking for 147-174 runs in a second pass so downloads are all attempted first
for spec in "356 147" "357 148" "358 149" "359 150" "360 151" "333 152" "334 153" "335 154" "336 155" "337 156" "338 157" "339 158" "340 159" "341 160" "342 161" "343 162" "344 163" "345 164" "346 165" "347 166" "348 167" "349 168" "350 169" "351 170" "352 171" "353 172" "354 173" "355 174"; do
  set -- $spec; vid=$1; tile=$2
  D="video$vid"
  if [ -s "$D/v$vid.mp4" ] && [ ! -f "$D/FAILED.md" ]; then
    stage_tracker "$vid"
    # AV1 -> H.264 working copy if needed (check codec; only for tracking input)
    CODEC=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$D/v$vid.mp4" 2>/dev/null)
    if [ "$CODEC" = "av1" ] && [ ! -f "$D/v$vid-h264.mp4" ]; then
      ffmpeg -y -v error -i "$D/v$vid.mp4" -c:v libx264 -pix_fmt yuv420p "$D/v$vid-h264.mp4"
      echo "$vid: AV1 -> H.264 copy made"
    fi
    track_one "$vid"
    python3 -c "
import json, os
p='/home/hatch/workspace/video-mocap/miss-anjela-chunk-140-174-progress.json'
prog=json.load(open(p))
ok = os.path.exists('video$vid/v$vid_pose.csv')
for t in prog['tiles']:
    if t['tile']==$tile: t['status']='tracked' if ok else 'track-failed-needs-review'
json.dump(prog, open(p,'w'), indent=1)
"
  fi
done
echo "=== 140-174 finish run ended $(date -u +%FT%TZ) ==="
