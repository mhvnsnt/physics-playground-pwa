#!/usr/bin/env python3
"""Build a retarget_generic.py config from a probe JSON using Rigify
DEF- naming patterns (the Adri/Scarlett family). Prints the map for
human review; writes config JSON. Usage:
  make_config.py probe.json ModelName out_config.json [keep1,keep2]"""
import json
import re
import sys

probe = json.load(open(sys.argv[1]))
NAME = sys.argv[2]
OUT = sys.argv[3]
KEEP = sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else []
_armwant = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else None
arm = next((a for a in probe['armatures'] if a['name'] == _armwant), probe['armatures'][0]) \
    if _armwant else probe['armatures'][0]
bones = {b['name']: b for b in arm['bones']}
names = set(bones)

M = {}

def add(t, d, f=1.0):
    if t in names:
        M[t] = [d, f]
        return True
    return False

# --- spine chain: the SERIAL DEF-spine line only (each bone's parent
# is the previous one). Some exports carry extra DEF-spine.NNN bones
# (breasts/face on ORG-* parents, wild rest dirs) that are not spine
# segments; walking the parent chain excludes them.
_children = {}
for _b in bones.values():
    if _b['parent']:
        _children.setdefault(_b['parent'], []).append(_b['name'])
spine = []
_cur = 'DEF-spine'
while _cur in names and len(spine) <= 40:
    spine.append(_cur)
    _nxt = [c for c in _children.get(_cur, []) if re.fullmatch(r'DEF-spine\.\d+', c)]
    if not _nxt:
        break
    _cur = sorted(_nxt)[0]
assert spine, 'no DEF-spine chain'
hips_target = spine[0]
add(spine[0], 'DEF-hips')
n = len(spine)
extra_heads = max(0, n - 6)
neck_idx = n - 2 - extra_heads
donor_mid = ['DEF-spine.001', 'DEF-spine.002', 'DEF-spine.003']
mids = spine[1:neck_idx]
for i, t in enumerate(mids):
    if len(mids) == 1:
        di = 1
    else:
        di = round(i * 2 / (len(mids) - 1))
    add(t, donor_mid[di])
add(spine[neck_idx], 'DEF-neck')
for t in spine[neck_idx + 1:]:
    add(t, 'DEF-head')

for s in ('L', 'R'):
    add(f'DEF-shoulder.{s}', f'DEF-shoulder.{s}')
    add(f'DEF-upper_arm.{s}', f'DEF-upper_arm.{s}')
    add(f'DEF-upper_arm.{s}.001', f'DEF-upper_arm.{s}')
    has_seg = f'DEF-forearm.{s}.001' in names
    add(f'DEF-forearm.{s}', f'DEF-forearm.{s}', 0.5 if has_seg else 1.0)
    add(f'DEF-forearm.{s}.001', f'DEF-forearm.{s}')
    add(f'DEF-hand.{s}', f'DEF-hand.{s}')
    add(f'DEF-thigh.{s}', f'DEF-thigh.{s}')
    add(f'DEF-thigh.{s}.001', f'DEF-thigh.{s}')
    has_seg = f'DEF-shin.{s}.001' in names
    add(f'DEF-shin.{s}', f'DEF-shin.{s}', 0.5 if has_seg else 1.0)
    add(f'DEF-shin.{s}.001', f'DEF-shin.{s}')
    add(f'DEF-foot.{s}', f'DEF-foot.{s}')
    add(f'DEF-toe.{s}', f'DEF-toe.{s}')
    for i in ('01', '02', '03', '04'):
        add(f'DEF-palm.{i}.{s}', f'DEF-hand.{s}')
    for f in ('f_index.01', 'f_index.02', 'f_index.03', 'f_middle.01', 'f_middle.02',
              'f_middle.03', 'f_pinky.01', 'f_pinky.02', 'f_pinky.03', 'f_ring.01',
              'f_ring.02', 'f_ring.03', 'thumb.01', 'thumb.02', 'thumb.03'):
        add(f'DEF-{f}.{s}', f'DEF-{f}.{s}')

RIDE = []
for k in RIDE:
    del M[k]
cfg = {
    'map': M,
    'ride': RIDE,
    'armature': sys.argv[4] if len(sys.argv) > 4 else arm['name'],
    'hips_target': hips_target,
    'clips': [['Idle_Loop', NAME + 'Idle'], ['Walk_Loop', NAME + 'Walk']],
    'keep': KEEP,
}
json.dump(cfg, open(OUT, 'w'), indent=1)
print('bones total:', len(names), '| mapped:', len(M), '| ride:', len(RIDE))
print('hips_target:', hips_target, '| spine chain:', spine)
print('wrote', OUT)
