import csv, json, sys, statistics
from pathlib import Path
d = Path(sys.argv[1]); n = sys.argv[2]
def rows(name):
    p = d / name
    if not p.exists(): return []
    with open(p) as f: return list(csv.DictReader(f))
def fnum(r, k):
    try:
        v = r.get(k, '')
        return float(v) if v not in ('', None) else None
    except: return None
def med(vals):
    vals = [v for v in vals if v is not None]
    return round(statistics.median(vals), 4) if vals else None
def detrend_sd(vals, w=15):
    vals = [v for v in vals if v is not None]
    if len(vals) < w*2: return None
    res = []
    for i in range(len(vals)):
        lo, hi = max(0, i-w), min(len(vals), i+w+1)
        m = statistics.median(vals[lo:hi])
        res.append(vals[i]-m)
    return round(statistics.pstdev(res), 4)
pose = rows(f'v{n}_pose.csv'); face = rows(f'v{n}_face_mesh.csv')
blend = rows(f'v{n}_face_blendshapes.csv'); eyes = rows(f'v{n}_eyes_lips.csv')
hands = rows(f'v{n}_hands.csv'); params = rows(f'v{n}_body_params.csv')
pose_det = [r for r in pose if r.get('detected') == '1']
upright = sum(1 for r in pose_det if (fnum(r,'hip_cy') or 0) > (fnum(r,'sh_cy') or 0))
out = {
 'frames': len(pose),
 'pose_det': len(pose_det),
 'face_det': sum(1 for r in face if r.get('detected') == '1'),
 'blend_det': sum(1 for r in blend if r.get('detected') == '1'),
 'eyes_det': sum(1 for r in eyes if r.get('detected') == '1'),
 'hand_frames': sum(1 for r in hands if r.get('detected') == '1'),
 'hand_total': sum(int(r.get('n_hands', 0) or 0) for r in hands),
 'param_rows': len(params),
 'seg_det': sum(1 for r in params if r.get('seg_detected') == '1'),
 'upright_frames': upright,
 'horizontal_frames': len(pose_det) - upright,
 'pose_medians': {
   'shoulder_width_pose_norm_median': med([fnum(r,'shoulder_width') for r in pose_det]),
   'hip_width_pose_norm_median': med([fnum(r,'hip_width') for r in pose_det]),
   'hip_cx_median': med([fnum(r,'hip_cx') for r in pose_det]),
   'hip_cy_median': med([fnum(r,'hip_cy') for r in pose_det]),
   'hip_cx_range': [min(v for v in [fnum(r,'hip_cx') for r in pose_det] if v is not None), max(v for v in [fnum(r,'hip_cx') for r in pose_det] if v is not None)] if pose_det else None,
   'hip_cy_range': [min(v for v in [fnum(r,'hip_cy') for r in pose_det] if v is not None), max(v for v in [fnum(r,'hip_cy') for r in pose_det] if v is not None)] if pose_det else None,
 },
 'sil_px_medians': {k: med([fnum(r, k) for r in params]) for k in
   ['shoulder_width_mask_px','hip_width_mask_px','waist_width_mask_px','chest_width_mask_px','thigh_width_mask_px','calf_width_mask_px']},
 'jiggle_proxies': {
   'hip_width_sd': detrend_sd([fnum(r,'hip_width') for r in pose_det]),
   'shoulder_width_sd': detrend_sd([fnum(r,'shoulder_width') for r in pose_det]),
   'hip_cy_sd': detrend_sd([fnum(r,'hip_cy') for r in pose_det]),
 },
}
print(json.dumps(out, indent=1))
