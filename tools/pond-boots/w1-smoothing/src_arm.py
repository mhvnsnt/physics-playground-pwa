import csv, numpy as np, math
rows=[]
with open('/home/hatch/workspace/video-mocap/video471/v471_pose.csv') as f:
    r=csv.DictReader(f)
    for row in r: rows.append(row)
def g(row,k):
    try: return float(row[k])
    except: return np.nan
# left arm segment angles (2D, image plane): shoulder->elbow, elbow->wrist
# angle from straight down, degrees, like the limb probe
def seg_angle(x1,y1,x2,y2):
    # vector from joint1 to joint2; angle from straight down (0,1 in image y-down = down)
    dx, dy = x2-x1, y2-y1
    return math.degrees(math.atan2(dx, dy))
win = rows[1867:2103]
print("src frame | l_elbow_v l_wrist_v | upperArm angle | forearm angle | r_elbow_v r_wrist_v | R upperArm | R forearm")
for i in range(0, 236, 1):
    r = win[i]
    la = seg_angle(g(r,'l_shoulder_x'),g(r,'l_shoulder_y'),g(r,'l_elbow_x'),g(r,'l_elbow_y'))
    fa = seg_angle(g(r,'l_elbow_x'),g(r,'l_elbow_y'),g(r,'l_wrist_x'),g(r,'l_wrist_y'))
    ra = seg_angle(g(r,'r_shoulder_x'),g(r,'r_shoulder_y'),g(r,'r_elbow_x'),g(r,'r_elbow_y'))
    rfa = seg_angle(g(r,'r_elbow_x'),g(r,'r_elbow_y'),g(r,'r_wrist_x'),g(r,'r_wrist_y'))
    f = int(r['frame'])
    # print only around the snap frames + every 20th
    if f in (1938,1939,1940,1941,1942,1943,1983,1984,1985,1986,2039,2040,2041,2042,2043) or i%20==0:
        print(f"{f} | {g(r,'l_elbow_v'):.2f} {g(r,'l_wrist_v'):.2f} | {la:7.1f} | {fa:7.1f} | {g(r,'r_elbow_v'):.2f} {g(r,'r_wrist_v'):.2f} | {ra:7.1f} | {rfa:7.1f}")
# per-frame deltas of the source arm angles
def series(fn):
    return np.array([fn(r) for r in win])
la_s = series(lambda r: seg_angle(g(r,'l_shoulder_x'),g(r,'l_shoulder_y'),g(r,'l_elbow_x'),g(r,'l_elbow_y')))
fa_s = series(lambda r: seg_angle(g(r,'l_elbow_x'),g(r,'l_elbow_y'),g(r,'l_wrist_x'),g(r,'l_wrist_y')))
ra_s = series(lambda r: seg_angle(g(r,'r_shoulder_x'),g(r,'r_shoulder_y'),g(r,'r_elbow_x'),g(r,'r_elbow_y')))
rfa_s = series(lambda r: seg_angle(g(r,'r_elbow_x'),g(r,'r_elbow_y'),g(r,'r_wrist_x'),g(r,'r_wrist_y')))
for nm, s in [('L upperArm',la_s),('L forearm',fa_s),('R upperArm',ra_s),('R forearm',rfa_s)]:
    d = np.abs(np.diff(s))
    # unwrap-aware: also compute wrapped delta
    dw = np.abs((np.diff(s)+180)%360-180)
    top = np.argsort(dw)[::-1][:6]
    print(f"{nm}: src max wrapped |d|={np.max(dw):.1f} at src {[int(win[i+1]['frame']) for i in top]} vals {[round(float(dw[i]),1) for i in top]} median={np.median(dw):.2f} p95={np.percentile(dw,95):.2f}")
# thigh angle series (hip->knee) for legs
thl = series(lambda r: seg_angle(g(r,'l_hip_x'),g(r,'l_hip_y'),g(r,'l_knee_x'),g(r,'l_knee_y')))
thr = series(lambda r: seg_angle(g(r,'r_hip_x'),g(r,'r_hip_y'),g(r,'r_knee_x'),g(r,'r_knee_y')))
shl = series(lambda r: seg_angle(g(r,'l_knee_x'),g(r,'l_knee_y'),g(r,'l_ankle_x'),g(r,'l_ankle_y')))
shr = series(lambda r: seg_angle(g(r,'r_knee_x'),g(r,'r_knee_y'),g(r,'r_ankle_x'),g(r,'r_ankle_y')))
for nm, s in [('L thigh',thl),('R thigh',thr),('L shin',shl),('R shin',shr)]:
    dw = np.abs((np.diff(s)+180)%360-180)
    top = np.argsort(dw)[::-1][:6]
    print(f"{nm}: src max wrapped |d|={np.max(dw):.1f} at src {[int(win[i+1]['frame']) for i in top]} vals {[round(float(dw[i]),1) for i in top]} median={np.median(dw):.2f} p95={np.percentile(dw,95):.2f}")
