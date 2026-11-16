"""v9 prototype probe: is the forearm's tracked 3D direction (wrist - elbow)
keyable where the 2D bend angle spins? Measures, for Pond 333:
- forearm 3D direction change per frame (deg) L/R
- forearm 2D length (foreshortening) f14-30
- wrist / elbow 2D displacement per frame f14-30
- z smoothness for wrist/elbow
Uses the smoothed pose CSV (v333_pose_smooth.csv). No Blender.
"""
import csv, math
import numpy as np

CSV = '/home/hatch/workspace/pond-boots-work/w1-smoothing/v333_pose_smooth.csv'
rows = list(csv.DictReader(open(CSV)))

def j(r, name):
    return np.array([float(r[f'{name}_x']), float(r[f'{name}_y']), float(r[f'{name}_z'])])

def j2(r, name):
    return np.array([float(r[f'{name}_x']), float(r[f'{name}_y'])])

def ang_between(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na < 1e-9 or nb < 1e-9:
        return float('nan')
    c = np.clip(np.dot(a, b) / (na * nb), -1, 1)
    return math.degrees(math.acos(c))

for side in ('l', 'r'):
    dirs3 = []
    dirs2 = []
    for r in rows:
        w, e = j(r, f'{side}_wrist'), j(r, f'{side}_elbow')
        dirs3.append(w - e)
        w2, e2 = j2(r, f'{side}_wrist'), j2(r, f'{side}_elbow')
        dirs2.append(w2 - e2)
    ch3 = [ang_between(dirs3[i], dirs3[i + 1]) for i in range(len(dirs3) - 1)]
    ch2 = [ang_between(dirs2[i], dirs2[i + 1]) for i in range(len(dirs2) - 1)]
    ch3 = np.array([c for c in ch3 if not math.isnan(c)])
    ch2 = np.array([c for c in ch2 if not math.isnan(c)])
    print(f"--- forearm.{side.upper()} 3D direction change/frame: max {ch3.max():.1f} p95 {np.percentile(ch3,95):.1f} med {np.median(ch3):.2f}")
    print(f"--- forearm.{side.upper()} 2D direction change/frame: max {ch2.max():.1f} p95 {np.percentile(ch2,95):.1f} med {np.median(ch2):.2f}")
    top = np.argsort(ch3)[-5:][::-1]
    print(f"    3D worst frames: {[(int(i+1), round(float(ch3[i]),1)) for i in top]}")
    top2 = np.argsort(ch2)[-5:][::-1]
    print(f"    2D worst frames: {[(int(i+1), round(float(ch2[i]),1)) for i in top2]}")

print("\n=== snap window f14-30: forearm 2D length, wrist/elbow 2D step, z ===")
for r in rows[13:31]:
    f = int(r['frame'])
    line = f"f{f:>3} "
    for side in ('l', 'r'):
        w2, e2 = j2(r, f'{side}_wrist'), j2(r, f'{side}_elbow')
        l2 = np.linalg.norm(w2 - e2)
        wz, ez = float(r[f'{side}_wrist_z']), float(r[f'{side}_elbow_z'])
        line += f"{side.upper()}:len2D={l2:.4f} wz={wz:+.3f} ez={ez:+.3f} | "
    print(line)

print("\n=== wrist 2D step per frame (normalized units), f14-30 ===")
for side in ('l', 'r'):
    steps = []
    for i in range(13, 30):
        a, b = j2(rows[i], f'{side}_wrist'), j2(rows[i + 1], f'{side}_wrist')
        steps.append(np.linalg.norm(b - a))
    print(f"{side.upper()} wrist steps f14->30: max {max(steps):.4f} mean {np.mean(steps):.4f} "
          f"steps={[round(float(s),4) for s in steps]}")
print("\n=== elbow 2D step per frame, f14-30 ===")
for side in ('l', 'r'):
    steps = []
    for i in range(13, 30):
        a, b = j2(rows[i], f'{side}_elbow'), j2(rows[i + 1], f'{side}_elbow')
        steps.append(np.linalg.norm(b - a))
    print(f"{side.upper()} elbow steps f14->30: max {max(steps):.4f} mean {np.mean(steps):.4f}")

print("\n=== z step per frame (wrist/elbow), whole clip ===")
for side in ('l', 'r'):
    for jn in ('wrist', 'elbow'):
        zs = np.array([float(r[f'{side}_{jn}_z']) for r in rows])
        dz = np.abs(np.diff(zs))
        print(f"{side}.{jn} z: range {zs.min():+.3f}..{zs.max():+.3f} max step {dz.max():.4f} p95 {np.percentile(dz,95):.4f} med {np.median(dz):.4f}")
