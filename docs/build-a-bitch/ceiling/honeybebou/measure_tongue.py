"""Measure the green tongue per frame from the Honeybebou reel.
MediaPipe tongueOut reads 0.000 all clip (confirmed in tracked.json analysis,
same as the Nov 8 katyana take) — so the tongue envelope is measured from the
video itself: the tongue is coated vivid green, a colour found nowhere else
on the face. Per frame: green-pixel count + tongue-tip y (lowest green pixel)
+ centroid x (wiggle) inside the mouth ROI anchored on the tracked landmarks
(61/291 corners, 13/14 lips, 152 chin); ROI interpolated across face-missing
frames. Output: tongue.json {fps, frames: [{i, green_px, tip_y, tip_x, cx, ext}]}
Run: pose-venv python measure_tongue.py
"""
import json
import cv2
import numpy as np

BASE = '/home/hatch/workspace/_honeybebou-face-20261117'
VIDEO = '/tmp/honeybebou-reel/reel_h264.mp4'
TRACKED = BASE + '/tracked.json'
OUT = BASE + '/tongue.json'

D = json.load(open(TRACKED))
fr = D['frames']
fps = float(D['fps'])
N = len(fr)

cap = cv2.VideoCapture(VIDEO)
W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# --- mouth ROI per frame from landmarks, interpolated over gaps ---
def lm_xy(frame, idx):
    if 'flm' not in frame:
        return None
    p = frame['flm'][idx]
    return (p[0] * W, p[1] * H)

rois = []
for f in fr:
    cL = lm_xy(f, 61); cR = lm_xy(f, 291); up = lm_xy(f, 13); lo = lm_xy(f, 14); chin = lm_xy(f, 152)
    if None in (cL, cR, up, lo, chin):
        rois.append(None)
    else:
        x0 = int(min(cL[0], cR[0]) - 60); x1 = int(max(cL[0], cR[0]) + 60)
        y0 = int(min(up[1], lo[1]) - 40); y1 = int(chin[1] + 420)  # tongue extends well below chin
        rois.append((max(0, x0), max(0, y0), min(W, x1), min(H, y1)))
# interpolate None ROIs from neighbours
idxs = [i for i, r in enumerate(rois) if r]
for i, r in enumerate(rois):
    if r is None:
        prev = max([j for j in idxs if j < i], default=None)
        nxt = min([j for j in idxs if j > i], default=None)
        if prev is not None and nxt is not None:
            a = rois[prev]; b = rois[nxt]; t = (i - prev) / (nxt - prev)
            rois[i] = tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(4))
        elif prev is not None:
            rois[i] = rois[prev]
        else:
            rois[i] = rois[nxt]

out = []
i = 0
while True:
    ok, bgr = cap.read()
    if not ok or i >= N:
        break
    x0, y0, x1, y1 = rois[i]
    roi = bgr[y0:y1, x0:x1]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    # vivid green: hue ~35-85 (OpenCV 0-179), high saturation+value
    mask = cv2.inRange(hsv, np.array([35, 80, 60]), np.array([85, 255, 255]))
    # clean speckle
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    npx = int(cv2.countNonZero(mask))
    ys, xs = np.where(mask > 0)
    if npx > 30:
        tip_y = int(ys.max()) + y0
        tip_x = int(xs[ys.argmax()]) + x0
        cx = float(xs.mean()) + x0
        cy = float(ys.mean()) + y0
    else:
        tip_y = None; tip_x = None; cx = None; cy = None
    out.append({'i': i, 'green_px': npx, 'tip_y': tip_y, 'tip_x': tip_x, 'cx': cx, 'cy': cy})
    i += 1
cap.release()

# extension: tip_y relative to lip line (landmark 13/14 mean y) per frame, normalised 0..1
for r, f in zip(out, fr):
    lip = lm_xy(f, 13) or lm_xy(f, 14)
    if r['tip_y'] is not None and lip is not None:
        r['ext_raw'] = round((r['tip_y'] - lip[1]) / 400.0, 4)  # ~400px = full extension past chin
    else:
        r['ext_raw'] = 0.0
json.dump({'fps': fps, 'count': len(out), 'frames': out}, open(OUT, 'w'))
mx = max(r['green_px'] for r in out)
pk = max(range(len(out)), key=lambda k: out[k]['green_px'])
print('DONE frames', len(out), 'max green_px', mx, '@f%d (%.2fs)' % (pk, pk / fps))
print('frames with green>500:', sum(1 for r in out if r['green_px'] > 500))
print('frames with green>30:', sum(1 for r in out if r['green_px'] > 30))
