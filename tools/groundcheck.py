import sys

sys.path.insert(0, '.')
from pose_eval import parse, worlds_at, sample  # noqa: E402

# Usage: groundcheck.py <glb> <idleClip> [thighBone] [footBone]
# Prints rest->posed head Y for thigh + foot at idle t=1.0 and fails
# (exit 1) if |delta| > 0.15 on either. Catches FK/LOC grounding bugs
# that direction-verify and autofit stills both miss.
f, clip = sys.argv[1], sys.argv[2]
thigh = sys.argv[3] if len(sys.argv) > 3 else None
foot = sys.argv[4] if len(sys.argv) > 4 else None
j, binb = parse(f)
n2i = {n.get('name'): i for i, n in enumerate(j['nodes'])}
if thigh is None:
    thigh = next((b for b in ('thigh_stretch.l', 'DEF-thigh.L', 'Thigh.L', 'thigh.L') if b in n2i), None)
if foot is None:
    foot = next((b for b in ('foot.l', 'DEF-foot.L', 'Foot.L', 'foot.L') if b in n2i), None)
anim = next(a for a in j['animations'] if a['name'] == clip)
Wr = worlds_at(j, {})
Wp = worlds_at(j, sample(j, binb, anim, 1.0))
ok = True
for label, bn in (('thigh', thigh), ('foot', foot)):
    if bn is None:
        print(label, 'bone not found — skipped')
        continue
    d = float(Wp[n2i[bn]][1, 3] - Wr[n2i[bn]][1, 3])
    verdict = 'OK' if abs(d) <= 0.15 else 'FLOAT/ SINK FAIL'
    if abs(d) > 0.15:
        ok = False
    print('%s %s rest Y %.3f -> posed Y %.3f (delta %+.3f) %s' % (
        label, bn, float(Wr[n2i[bn]][1, 3]), float(Wp[n2i[bn]][1, 3]), d, verdict))
print('GROUNDCHECK', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
