#!/bin/bash
# v375 Adri chunked retarget: straight whole-clip runs died rc -9 (OOM) 3 times.
# Split by source frame range; retarget.py keys detected rows sequentially, so
# each half is a self-contained retarget. Labelled part1/part2, never whole.
set -u
BASE=/home/hatch/workspace/video-mocap/retarget-361-375
BLENDER=/home/hatch/workspace/blender/blender-5.2.0-linux-x64/blender
RET=/home/hatch/workspace/video-mocap/retarget.py
ADRI=/home/hatch/workspace/hold-none-work/phone-glbs/adri_phone.glb
LOG=$BASE/retarget-361-375-log.json

python3 - "$BASE" << 'PY'
import csv, sys
base = sys.argv[1]
rows = list(csv.DictReader(open('/home/hatch/workspace/video-mocap/video375/vpose.csv')))
hdr = list(rows[0].keys())
for name, lo, hi in (('v375_part1_pose.csv', 0, 939), ('v375_part2_pose.csv', 940, 1878)):
    sel = [r for r in rows if lo <= int(r['frame']) <= hi]
    with open(f'{base}/{name}', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        w.writerows(sel)
    print(name, 'rows', len(sel), 'det', sum(1 for r in sel if r.get('detected') == '1'), flush=True)
PY

run_part() {
  local csv=$1 out=$2 action=$3 seg=$4 det=$5 total=$6
  echo "=== $seg adri ==="
  $BLENDER --background --python $RET -- $ADRI "$csv" adri "$out" "$action" > "$BASE/v375_adri_${seg}.log" 2>&1
  local rc=$?
  echo "$seg rc=$rc"
  python3 - "$LOG" "$out" "$rc" "$seg" "$det" "$total" << 'PY'
import json, os, sys
logp, out, rc, seg, det, total = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
log = json.load(open(logp))
res = {"error": open(f"/home/hatch/workspace/video-mocap/retarget-361-375/v375_adri_{seg}.log").read()[-500:]}
for line in open(f"/home/hatch/workspace/video-mocap/retarget-361-375/v375_adri_{seg}.log"):
    line = line.strip()
    if line.startswith("{") and "frames_keyed" in line:
        res = json.loads(line)
res.update({"video": 375, "segment": seg, "model": "adri", "out": out,
            "src_frames": total, "src_detected": det,
            "size_bytes": os.path.getsize(out) if os.path.exists(out) else None,
            "rc": rc,
            "pipeline": "retarget.py 2D-plane proxy RETARGETED_2D_PROXY, Blender 5.2.0",
            "base_glb": "/home/hatch/workspace/hold-none-work/phone-glbs/adri_phone.glb"})
log.append(res)
json.dump(log, open(logp, "w"), indent=1)
print(json.dumps(res)[:400])
PY
}

run_part "$BASE/v375_part1_pose.csv" "$BASE/v375_part1-adri-retarget.glb" RETARGETED_v375_part1_adri part1 938 940
run_part "$BASE/v375_part2_pose.csv" "$BASE/v375_part2-adri-retarget.glb" RETARGETED_v375_part2_adri part2 939 939
echo "CHUNKED DONE"
ls -lh "$BASE"/v375_part*-adri-retarget.glb
