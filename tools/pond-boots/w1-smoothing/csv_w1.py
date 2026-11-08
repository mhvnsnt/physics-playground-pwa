import csv, numpy as np
rows=[]
with open('/home/hatch/workspace/video-mocap/video471/v471_pose.csv') as f:
    r=csv.DictReader(f)
    for row in r: rows.append(row)
print("total rows:", len(rows))
# W1 window: source f1867..2102 (Blender 1868..2103). Also full clip stats for context.
def get(row, k):
    try: return float(row[k])
    except: return np.nan
keys = ['torso_lean_deg','hip_cy','hip_cx','sh_cx','sh_cy','hip_width','shoulder_width']
# detection + visibility in window
win = rows[1867:2103]
print("W1 window frames:", win[0]['frame'], "to", win[-1]['frame'])
det = np.array([int(r['detected']) for r in win])
print("detected==0 in W1:", int(np.sum(det==0)), "frames:", [int(win[i]['frame']) for i in np.where(det==0)[0][:20]])
# visibility of key joints
for j in ['l_hip','r_hip','l_knee','r_knee','l_ankle','r_ankle','l_shoulder','r_shoulder','l_elbow','r_elbow','l_wrist','r_wrist','nose']:
    v = np.array([get(r, j+'_v') for r in win])
    print(f"  {j}: vis<0.5 in {int(np.sum(v<0.5))}/236 frames, min={np.nanmin(v):.2f}, median={np.nanmedian(v):.2f}")
# per-frame deltas of key signals
for k in keys:
    s = np.array([get(r,k) for r in win])
    d = np.abs(np.diff(s))
    top = np.argsort(d)[::-1][:8]
    print(f"{k}: median|d|={np.nanmedian(d):.4f} p95={np.nanpercentile(d,95):.4f} max={np.nanmax(d):.4f} at src frames {[int(win[i+1]['frame']) for i in top[:5]]} vals {[round(float(d[i]),3) for i in top[:5]]}")
# 2D joint positions: compute per-frame euclidean delta for hips/knees/shoulders (x,y normalized)
for j in ['l_hip','r_hip','l_knee','r_knee','l_shoulder','r_shoulder','l_elbow','r_elbow','l_wrist','r_wrist','l_ankle','r_ankle']:
    x = np.array([get(r,j+'_x') for r in win]); y = np.array([get(r,j+'_y') for r in win])
    d = np.sqrt(np.diff(x)**2 + np.diff(y)**2)
    top = np.argsort(d)[::-1][:5]
    print(f"{j} pos: median|d|={np.nanmedian(d):.4f} p95={np.nanpercentile(d,95):.4f} max={np.nanmax(d):.4f} at src {[int(win[i+1]['frame']) for i in top]} vals {[round(float(d[i]),3) for i in top]}")
# holds: consecutive identical values in torso_lean / hip_cy
for k in ['torso_lean_deg','hip_cy']:
    s = np.array([get(r,k) for r in win])
    same = np.where(np.diff(s)==0)[0]
    print(f"{k}: exact-repeat adjacent pairs: {len(same)} at src {[int(win[i+1]['frame']) for i in same[:15]]}")
