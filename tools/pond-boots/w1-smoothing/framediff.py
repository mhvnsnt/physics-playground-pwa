import cv2, numpy as np, os, sys, json

def diff_series(d):
    files = sorted(f for f in os.listdir(d) if f.endswith('.png'))
    prev = None; diffs = []
    for f in files:
        g = cv2.imread(os.path.join(d, f), cv2.IMREAD_GRAYSCALE)
        g = cv2.resize(g, (270, 480))
        if prev is not None:
            diffs.append(float(np.mean(np.abs(g.astype(np.int16) - prev.astype(np.int16)))))
        prev = g
    return np.array(diffs)

out = {}
for name, d in [('w1-v3','frames-v3'),('295','frames-295'),('333','frames-333'),('w2','frames-w2'),('052f','frames-052f')]:
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), d)
    s = diff_series(p)
    med = float(np.median(s))
    # snap score: diff / median of surrounding 10-frame window (excluding self)
    snaps = []
    for i, v in enumerate(s):
        lo, hi = max(0, i-5), min(len(s), i+6)
        neigh = np.concatenate([s[lo:i], s[i+1:hi]]) if i+1 < hi else s[lo:i]
        m = np.median(neigh) if len(neigh) else med
        snaps.append(v / m if m > 0.05 else 0.0)
    snaps = np.array(snaps)
    # top 15 diffs and top 15 snaps
    top_d = np.argsort(s)[::-1][:15]
    top_s = np.argsort(snaps)[::-1][:15]
    out[name] = dict(n=len(s), median=round(med,3), mean=round(float(np.mean(s)),3),
                     p95=round(float(np.percentile(s,95)),3), max=round(float(s.max()),3),
                     near_frozen=int(np.sum(s < 0.5)),
                     top_diff=[(int(i+1), round(float(s[i]),2)) for i in top_d],
                     top_snap=[(int(i+1), round(float(snaps[i]),2), round(float(s[i]),2)) for i in top_s])
    print(f"== {name}: n={len(s)} median={med:.2f} mean={np.mean(s):.2f} p95={np.percentile(s,95):.2f} max={s.max():.2f} near_frozen(<0.5)={int(np.sum(s<0.5))}")
    print("   top diffs (pair f->f+1, diff):", [(int(i+1), round(float(s[i]),2)) for i in top_d[:10]])
    print("   top snaps (pair, ratio, diff):", [(int(i+1), round(float(snaps[i]),2), round(float(s[i]),2)) for i in top_s[:10]])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'framediff.json'),'w'), indent=1)
