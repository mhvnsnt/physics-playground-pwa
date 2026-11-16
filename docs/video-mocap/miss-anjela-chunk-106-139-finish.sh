#!/bin/bash
# Finish chunk 106-139 remainder: v306 facts, v313 tracking, tiles 133-139 downloads+tracking.
# All output goes to this log; never stream tracker output to the caller.
cd ~/workspace/video-mocap || exit 1
LOG=miss-anjela-chunk-106-139-finish.log
exec >> "$LOG" 2>&1
echo "=== finish run started $(date -u +%FT%TZ) ==="

# 1. v306 facts
D=video306
ffprobe -v error -show_entries format=size,duration -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of default=noprint_wrappers=1 "$D/v306.mp4" > "$D/v306_facts.txt"
sha256sum "$D/v306.mp4" >> "$D/v306_facts.txt"
cat "$D/v306_facts.txt"

# 2. v313 tracking (already staged: track313.py + .task files)
D=video313
if [ ! -s "$D/v313_pose.csv" ]; then
  echo "--- tracking 313 ---"
  LD_LIBRARY_PATH=~/workspace/video-mocap/lib ~/workspace/video-mocap/venv/bin/python "$D/track313.py" > "$D/track313.log" 2>&1
  echo "313 tracker exit: $?"
  tail -3 "$D/track313.log"
  for f in pose face_mesh face_blendshapes eyes_lips hands body_params; do
    printf "v313_%s " "$f"; wc -l < "$D/v313_$f.csv" 2>/dev/null || echo MISSING
  done
else echo "313 already tracked, skipping"; fi

# 3. Tiles 133-139: download, then track on success
python3 - << 'PY' > miss-anjela-chunk-106-139-finish-progress.json
import json
items = json.load(open('/home/hatch/workspace/video-mocap/miss-anjela-chunk-106-139.json'))
print(json.dumps([it for it in items if it[0] >= 133]))
PY
python3 - << 'PY'
import json, subprocess, os
items = json.load(open('/home/hatch/workspace/video-mocap/miss-anjela-chunk-106-139-finish-progress.json'))
# finish-progress.json currently holds the raw list; rewrite as we go
results = []
for tile, reel, vid in items:
    d = f'/home/hatch/workspace/video-mocap/video{vid}'
    os.makedirs(d, exist_ok=True)
    with open(f'{d}/CLAIM.txt', 'w') as f:
        f.write(f'Claimed by Miss Anjela tiles 38-174 batch, chunk 106-139: tile {tile} = reel {reel}, Miss Anjela Facebook Reels grid, profile 61574768731891, verified 2026-11-04.\n')
    mp4 = f'{d}/v{vid}.mp4'
    ok = False; err = ''
    if os.path.exists(f'{d}/FAILED.md'):
        # Already failed in a previous (killed) run: do not retry the same forms.
        results.append({'tile': tile, 'reel': reel, 'video': vid, 'status': 'failed',
                        'error': open(f'{d}/FAILED.md').read()[:300]})
        print(f'tile {tile} video {vid}: FAILED (recorded in earlier run, not retried)', flush=True)
        continue
    if not os.path.exists(mp4):
        for url in (f'https://www.facebook.com/reel/{reel}/', f'https://m.facebook.com/watch/?v={reel}/'):
            r = subprocess.run(['python3', '-m', 'yt_dlp', '-o', mp4, url],
                               capture_output=True, text=True, timeout=600)
            if r.returncode == 0 and os.path.exists(mp4) and os.path.getsize(mp4) > 0:
                ok = True; break
            err = (r.stderr or r.stdout or '')[-300:]
        if not ok:
            with open(f'{d}/FAILED.md', 'w') as f:
                f.write(f'# Video {vid} FAILED\n\n- Tile: {tile}\n- Reel ID: {reel}\n- Canonical: https://www.facebook.com/reel/{reel}/\n- Error: {err}\n')
            results.append({'tile': tile, 'reel': reel, 'video': vid, 'status': 'failed', 'error': err})
            print(f'tile {tile} video {vid}: FAILED', flush=True)
            continue
    else:
        ok = True
    # track on success
    print(f'tile {tile} video {vid}: downloaded, tracking...', flush=True)
    results.append({'tile': tile, 'reel': reel, 'video': vid, 'status': 'downloaded-needs-track'})
    print(f'tile {tile} video {vid}: {results[-1]}', flush=True)
json.dump(results, open('/home/hatch/workspace/video-mocap/miss-anjela-chunk-106-139-finish-progress.json', 'w'), indent=1)
print('downloads phase done')
PY
echo "=== finish downloads phase ended $(date -u +%FT%TZ) ==="
