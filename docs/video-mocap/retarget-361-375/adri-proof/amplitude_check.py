"""Adri vs Kiriko amplitude check (item 2 measurement) — reads the baked
RETARGETED GLBs directly, no render needed. Per pair: bones rotating >1 deg
from frame 0, max single-step angle, mean max-angle; Adri vs Kiriko."""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bone_motion import bone_rotation_motion

BASE = os.path.expanduser('~/workspace/video-mocap/retarget-361-375')
adri_files = sorted(glob.glob(os.path.join(BASE, '*-adri-retarget.glb')))
rows = []
for af in adri_files:
    stem = os.path.basename(af).replace('-adri-retarget.glb', '')
    # kiriko counterpart: same stem, or v375 parts vs whole
    kf = os.path.join(BASE, stem + '-kiriko-retarget.glb')
    if not os.path.exists(kf) and stem.startswith('v375_part'):
        kf = os.path.join(BASE, 'v375_whole-kiriko-retarget.glb')
    if not os.path.exists(kf):
        rows.append({'clip': stem, 'kiriko_glb': None, 'note': 'no kiriko counterpart file'})
        continue
    a_rot, a_tr = bone_rotation_motion(af)
    k_rot, k_tr = bone_rotation_motion(kf)
    def summ(rot):
        moving = {n: v for n, v in rot.items() if v[0] > 1.0}
        return {'bones_keyed': len(rot), 'bones_moving_gt1': len(moving),
                'max_angle': round(max((v[0] for v in rot.values()), default=0), 1),
                'max_step': round(max((v[1] for v in rot.values()), default=0), 1),
                'mean_max_angle': round(float(sum(v[0] for v in rot.values()) / max(len(rot), 1)), 2),
                'top_movers': sorted(((n, round(v[0], 1)) for n, v in moving.items()),
                                     key=lambda t: -t[1])[:5]}
    rows.append({'clip': stem, 'adri': summ(a_rot), 'kiriko': summ(k_rot)})
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'AMPLITUDE-CHECK.json')
json.dump(rows, open(out, 'w'), indent=1)
for r in rows:
    if 'adri' not in r:
        print(r['clip'], 'NO KIRIKO FILE'); continue
    a, k = r['adri'], r['kiriko']
    print(f"{r['clip']}: Adri moving {a['bones_moving_gt1']}/{a['bones_keyed']} max {a['max_angle']} step {a['max_step']} mean {a['mean_max_angle']} | Kiriko moving {k['bones_moving_gt1']}/{k['bones_keyed']} max {k['max_angle']} step {k['max_step']} mean {k['mean_max_angle']}")
print('wrote', out)
