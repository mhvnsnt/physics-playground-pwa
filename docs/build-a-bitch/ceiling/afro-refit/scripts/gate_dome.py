import sys, json
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')
from headsurf import HeadSurf

D = np.load('/home/hatch/workspace/_afro-refit-20261110/work/dome.npz')
V, T = D['verts'], D['tris']
S = np.load('/home/hatch/workspace/_hair-fit-20261109/scripts/head_closed.npz')
pv, pt = S['verts'], S['tris']
hs = HeadSurf()
sd, q, n, inside = hs.query(V)
# edge growth vs the SAME faces in the source patch: find patch face rows matching
# (dome tris are remapped patch faces; recompute by matching vert coordinate sets is
# fragile — instead growth is measured against patch edges directly: the dome IS the
# patch subset offset by 1.5mm, so compare per-tri max edge dome vs the patch tri with
# identical vertex positions before offset.)
# Rebuild the subset selection exactly as build_refit.py:
HEAD, UP, FWD, SIDE = S['head'], S['up'], S['fwd'], S['side']
TR = np.load('/home/hatch/workspace/_hair-fit-20261109/tmp/afro-track.npz'); track, track_az = TR['track'], TR['track_az']
def frame(P):
    rel = P - HEAD; return rel @ SIDE, rel @ UP, rel @ FWD
def interp_periodic(x, xp, fp):
    o = np.argsort(xp); xp, fp = xp[o], fp[o]
    xp3 = np.concatenate([xp-360, xp, xp+360]); fp3 = np.concatenate([fp, fp, fp])
    return np.interp(x, xp3, fp3)
tx, th, tz = frame(track)
px, ph, pz = frame(pv)
paz = np.degrees(np.arctan2(px, pz))
track_h = interp_periodic(paz, track_az, th)
above = (ph - track_h) >= -0.004
faces = pt[above[pt].all(axis=1)]
assert len(faces) == len(T), (len(faces), len(T))
def maxedges(Vv, Tt):
    a = np.linalg.norm(Vv[Tt[:,0]]-Vv[Tt[:,1]], axis=1)
    b = np.linalg.norm(Vv[Tt[:,1]]-Vv[Tt[:,2]], axis=1)
    c = np.linalg.norm(Vv[Tt[:,2]]-Vv[Tt[:,0]], axis=1)
    return np.maximum(np.maximum(a,b),c)
eo = maxedges(pv, faces); ef = maxedges(V, T)
growth = ef / np.maximum(eo, 1e-9)
bad = int(((ef > 0.050) & (growth > 3)).sum())
res = dict(
  verts=int(len(V)), tris=int(len(T)),
  sd_mm=dict(min=float(sd.min()*1000), p50=float(np.percentile(sd,50)*1000), p95=float(np.percentile(sd,95)*1000), max=float(sd.max()*1000)),
  inside=int(inside.sum()), anchor_abs_err_mm=dict(p95=float(np.percentile(np.abs(sd-0.0015),95)*1000), max=float(np.abs(sd-0.0015).max()*1000)),
  edge_mm=dict(orig_max=float(eo.max()*1000), new_max=float(ef.max()*1000)),
  growth=dict(p50=float(np.percentile(growth,50)), p99=float(np.percentile(growth,99)), max=float(growth.max())),
  bad_tris=bad,
  gate=dict(growth_max_le_2=float(growth.max()) <= 2.0, bad_zero=bad == 0,
            anchor_p95_le_0p5=float(np.percentile(np.abs(sd-0.0015),95)*1000) <= 0.5,
            anchor_inside_zero=int(inside.sum()) == 0))
res['gate']['PASS'] = all(res['gate'].values())
print(json.dumps(res, indent=1))
json.dump(res, open('/home/hatch/workspace/_afro-refit-20261110/work/dome-gate.json','w'), indent=1)
