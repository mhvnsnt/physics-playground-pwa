import cv2, numpy as np, os
base = '/home/hatch/workspace/pond-boots-work/w1-smoothing/frames-v3'
def load(n): return cv2.imread(os.path.join(base, f'f{n:04d}.png'))
def heat(a, b, out):
    A = load(a); B = load(b)
    d = cv2.absdiff(A, B)
    g = cv2.cvtColor(d, cv2.COLOR_BGR2GRAY)
    _, m = cv2.threshold(g, 30, 255, cv2.THRESH_BINARY)
    # stats
    ys, xs = np.where(m > 0)
    tot = int(np.sum(g > 30))
    # centroid of change
    cy, cx = (float(np.mean(ys)), float(np.mean(xs))) if len(ys) else (0,0)
    # split image into quadrants (top/bottom, left/right) by change mass
    h, w = g.shape
    q = {}
    for name, (y0,y1,x0,x1) in {'TL':(0,h//2,0,w//2),'TR':(0,h//2,w//2,w),'BL':(h//2,h,0,w//2),'BR':(h//2,h,w//2,w)}.items():
        q[name] = int(np.sum(g[y0:y1, x0:x1] > 30))
    print(f"pair {a}->{b}: changed px={tot} centroid(y={cy:.0f},x={cx:.0f}) quadrants={q}")
    # heat overlay: red where changed
    ov = B.copy()
    ov[m>0] = (0,0,255)
    out_img = cv2.addWeighted(B, 0.6, ov, 0.4, 0)
    cv2.putText(out_img, f"f{a} -> f{b}", (20,40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255,255,255), 2)
    cv2.imwrite(out, out_img)
for a,b in [(73,74),(100,101),(117,118),(118,119),(173,174),(193,194)]:
    heat(a,b,f'/home/hatch/workspace/pond-boots-work/w1-smoothing/diff_{a}_{b}.png')
