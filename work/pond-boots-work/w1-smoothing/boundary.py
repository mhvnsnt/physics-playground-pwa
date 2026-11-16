import json, numpy as np
d = json.load(open('/home/hatch/workspace/pond-boots-work/w1-smoothing/framediff.json'))
# recompute diff series quickly is expensive; instead re-derive from stored top lists? No - recompute from frames with cv2 (fast enough)
import cv2, os
def diff_series(path):
    files = sorted(f for f in os.listdir(path) if f.endswith('.png'))
    prev=None; diffs=[]
    for f in files:
        g = cv2.imread(os.path.join(path,f), cv2.IMREAD_GRAYSCALE)
        g = cv2.resize(g,(270,480))
        if prev is not None: diffs.append(float(np.mean(np.abs(g.astype(np.int16)-prev.astype(np.int16)))))
        prev=g
    return np.array(diffs)
base='/home/hatch/workspace/pond-boots-work/w1-smoothing'
for name,dd,nf in [('w1-v3','frames-v3',236),('295','frames-295',92),('333','frames-333',102),('w2','frames-w2',246),('052f','frames-052f',246)]:
    s = diff_series(os.path.join(base,dd))
    # chunk boundaries: 16-frame chunks, pair index i = frame i+1 -> i+2 (0-based i); boundary pairs are (16,32,48,...) in 1-based pair numbering = 0-based index 15,31,47...
    bidx = [i for i in range(len(s)) if (i+1) % 16 == 0]
    nb = np.array([v for i,v in enumerate(s) if i not in set(bidx)])
    b = s[bidx]
    print(f"{name}: boundary pairs n={len(b)} mean={b.mean():.2f} max={b.max():.2f} | non-boundary mean={nb.mean():.2f} max={nb.max():.2f} | boundary values: {[round(float(x),2) for x in b]}")
