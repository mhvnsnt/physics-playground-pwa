"""Afro refit v2 — WELDED DOME (parent ruling option (a), successor lane #3).

1. WELD: iteratively collapse patch edges < 3.0mm whose BOTH endpoints lie in
   the crumple region (violator-vert bbox + 3mm pad). Collapse to midpoint.
   Nothing outside the region moves; no topology outside the region changes
   (tris incident to a welded vert inherit its new position, as in any weld).
2. DOME: attempt C construction on the WELDED patch — subset above hairline
   track, true face normals (0.25mm weld-group averaged), seed +1.5mm, then
   iterate p <- nearest_surface_point(p) + surface_normal(p) x 1.5mm against
   HeadSurf (the ORIGINAL closed head surface) for 6 iterations.
3. GATE: growth measured per-tri vs the WELDED source triangulation.
Outputs: work/dome-welded.npz, work/dome-gate-welded.json, work/weld-report.json
"""
import sys, json
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')
from headsurf import HeadSurf
from scipy.spatial import cKDTree

W = '/home/hatch/workspace/_afro-refit-20261110/work'
HF = '/home/hatch/workspace/_hair-fit-20261109'
S = np.load(f'{HF}/scripts/head_closed.npz')
HEAD, UP, FWD, SIDE = S['head'], S['up'], S['fwd'], S['side']
pv0, pt0, pvn0 = S['verts'].astype(np.float64), S['tris'].copy(), S['vnormals'].astype(np.float64)
TR = np.load(f'{HF}/tmp/afro-track.npz'); track, track_az = TR['track'], TR['track_az']

def frame(P):
    rel = P - HEAD
    return rel @ SIDE, rel @ UP, rel @ FWD
def interp_periodic(x, xp, fp):
    o = np.argsort(xp); xp, fp = xp[o], fp[o]
    xp3 = np.concatenate([xp-360, xp, xp+360]); fp3 = np.concatenate([fp, fp, fp])
    return np.interp(x, xp3, fp3)

# ---------------- 1. WELD ----------------
# crumple region: violator-vert bbox (work/violator-region.json) + 3mm pad
VR = json.load(open(f'{W}/violator-region.json'))['viol_box_mm']
PAD = 0.003
rx = (VR['x'][0]/1000 - PAD, VR['x'][1]/1000 + PAD)
rh = (VR['h'][0]/1000 - PAD, VR['h'][1]/1000 + PAD)
rz = (VR['z'][0]/1000 - PAD, VR['z'][1]/1000 + PAD)
px, ph, pz = frame(pv0)
region = (px >= rx[0]) & (px <= rx[1]) & (ph >= rh[0]) & (ph <= rh[1]) & (pz >= rz[0]) & (pz <= rz[1])
print(f'region verts: {int(region.sum())} of {len(pv0)}  box x {rx[0]*1000:.1f}..{rx[1]*1000:.1f} h {rh[0]*1000:.1f}..{rh[1]*1000:.1f} z {rz[0]*1000:.1f}..{rz[1]*1000:.1f} mm')

pos = pv0.copy()
vn = pvn0.copy()
parent = list(range(len(pos)))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
THRESH = 0.003
tris = pt0.copy()
total_collapses = 0
for pass_i in range(60):
    roots = np.array([find(i) for i in range(len(pos))])
    T = roots[tris]
    keep = (T[:,0] != T[:,1]) & (T[:,1] != T[:,2]) & (T[:,2] != T[:,0])
    T = T[keep]
    E = np.unique(np.sort(np.concatenate([T[:, [0,1]], T[:, [1,2]], T[:, [2,0]]]), axis=1), axis=0)
    el = np.linalg.norm(pos[E[:,0]] - pos[E[:,1]], axis=1)
    cand = E[(el < THRESH) & region[E[:,0]] & region[E[:,1]]]
    if len(cand) == 0:
        print(f'weld converged at pass {pass_i}: no short region edges left')
        break
    cand_len = np.linalg.norm(pos[cand[:,0]] - pos[cand[:,1]], axis=1)
    cand = cand[np.argsort(cand_len)]
    used_this_pass = set()
    n_coll = 0
    for a, b in cand:
        ra, rb = find(int(a)), find(int(b))
        if ra == rb or ra in used_this_pass or rb in used_this_pass:
            continue
        # collapse rb into ra at midpoint; carry the normal
        pos[ra] = 0.5 * (pos[ra] + pos[rb])
        s = vn[ra] + vn[rb]
        vn[ra] = s / max(np.linalg.norm(s), 1e-12)
        parent[rb] = ra
        used_this_pass.add(ra); used_this_pass.add(rb)
        n_coll += 1
    total_collapses += n_coll
    print(f'weld pass {pass_i}: {n_coll} collapses')
    if n_coll == 0:
        break
roots = np.array([find(i) for i in range(len(pos))])
alive = np.unique(roots)
remap_w = -np.ones(len(pos), int); remap_w[alive] = np.arange(len(alive))
Tw = remap_w[roots[tris]]
keepw = (Tw[:,0] != Tw[:,1]) & (Tw[:,1] != Tw[:,2]) & (Tw[:,2] != Tw[:,0])
weld = dict(patch_verts_before=int(len(pv0)), patch_tris_before=int(len(pt0)),
            patch_verts_after=int(len(alive)), patch_tris_after=int(keepw.sum()),
            region_verts_before=int(region.sum()), collapses=int(total_collapses),
            threshold_mm=THRESH*1000,
            region_box_mm={'x': [rx[0]*1000, rx[1]*1000], 'h': [rh[0]*1000, rh[1]*1000], 'z': [rz[0]*1000, rz[1]*1000]})
print(json.dumps(weld, indent=1))
json.dump(weld, open(f'{W}/weld-report.json', 'w'), indent=1)
wv, wt, wvn = pos[alive], Tw[keepw], vn[alive]
np.savez(f'{W}/head_welded.npz', verts=wv, tris=wt, vnormals=wvn)

# ---------------- 2. DOME from welded patch (attempt C construction) ----------------
tx, th, tz = frame(track)
wx, wh, wz = frame(wv)
waz = np.degrees(np.arctan2(wx, wz))
track_h = interp_periodic(waz, track_az, th)
above = (wh - track_h) >= -0.004
faces = wt[above[wt].all(axis=1)]
used = np.unique(faces)
remap = -np.ones(len(wv), int); remap[used] = np.arange(len(used))
new_faces = remap[faces]
# true normals from the WELDED triangulation (area-weighted, sign-oriented,
# 0.25mm weld-group averaged) — same code path as build_refit.py v2/v3
_tv = wv[wt]
_fn = np.cross(_tv[:, 1] - _tv[:, 0], _tv[:, 2] - _tv[:, 0])
_fa = np.linalg.norm(_fn, axis=1)
_fn = _fn / np.maximum(_fa, 1e-15)[:, None]
_flip = np.einsum('ij,ij->i', _fn, wvn[wt[:, 0]]) < 0
_fn[_flip] *= -1
_nacc = np.zeros_like(wv)
for _k in range(3):
    np.add.at(_nacc, wt[:, _k], _fn * _fa[:, None])
_pairs = cKDTree(wv).query_pairs(0.00025)
_par = list(range(len(wv)))
def _find2(a):
    while _par[a] != a:
        _par[a] = _par[_par[a]]; a = _par[a]
    return _par[a]
for _a, _b in _pairs:
    _ra, _rb = _find2(_a), _find2(_b)
    if _ra != _rb:
        _par[_ra] = _rb
_roots = np.array([_find2(i) for i in range(len(wv))])
_gsum = np.zeros_like(wv); _gcnt = np.zeros(len(wv))
np.add.at(_gsum, _roots, _nacc); np.add.at(_gcnt, _roots, 1.0)
_ntrue = _gsum[_roots] / np.maximum(_gcnt[_roots], 1)[:, None]
_ntrue /= np.maximum(np.linalg.norm(_ntrue, axis=1, keepdims=True), 1e-12)
hs = HeadSurf()
_p = wv[used] + _ntrue[used] * 0.0015
for _it in range(6):
    _sd, _q, _n, _in = hs.query(_p)
    _p = _q + _n * 0.0015
    print(f'offset iter {_it}: sd mm p50 {np.percentile(_sd,50)*1000:.3f} min {_sd.min()*1000:.3f} max {_sd.max()*1000:.3f} inside {int(_in.sum())} max|sd-1.5| {np.abs(_sd-0.0015).max()*1000:.3f}mm')
dome_comp = _p
vn_out = _n
print(f'dome (welded): {len(used)} verts, {len(new_faces)} tris (welded patch {len(wv)}v/{len(wt)}t)')
E = np.sort(np.concatenate([new_faces[:, [0,1]], new_faces[:, [1,2]], new_faces[:, [2,0]]]), axis=1)
Eu, Ec = np.unique(E, axis=0, return_counts=True)
rim_v = np.unique(Eu[Ec == 1])
dx, dh, dz = frame(dome_comp)
rim_track_err = np.abs(dh[rim_v] - interp_periodic(np.degrees(np.arctan2(dx[rim_v], dz[rim_v])), track_az, th))
print(f'dome rim: {len(rim_v)} verts, |rim h - track h| p50 {np.percentile(rim_track_err,50)*1000:.1f}mm p95 {np.percentile(rim_track_err,95)*1000:.1f}mm max {rim_track_err.max()*1000:.1f}mm')
np.savez(f'{W}/dome-welded.npz', verts=dome_comp, tris=new_faces, rim=rim_v, normals=vn_out,
         src_faces=faces, src_verts=wv)

# ---------------- 3. GATE vs welded source ----------------
def maxedges(Vv, Tt):
    a = np.linalg.norm(Vv[Tt[:,0]]-Vv[Tt[:,1]], axis=1)
    b = np.linalg.norm(Vv[Tt[:,1]]-Vv[Tt[:,2]], axis=1)
    c = np.linalg.norm(Vv[Tt[:,2]]-Vv[Tt[:,0]], axis=1)
    return np.maximum(np.maximum(a,b),c)
eo = maxedges(wv, faces); ef = maxedges(dome_comp, new_faces)
growth = ef / np.maximum(eo, 1e-9)
bad = int(((ef > 0.050) & (growth > 3)).sum())
sd, q, n2, inside = hs.query(dome_comp)
res = dict(verts=int(len(dome_comp)), tris=int(len(new_faces)),
  sd_mm=dict(min=float(sd.min()*1000), p50=float(np.percentile(sd,50)*1000), p95=float(np.percentile(sd,95)*1000), max=float(sd.max()*1000)),
  inside=int(inside.sum()),
  anchor_abs_err_mm=dict(p95=float(np.percentile(np.abs(sd-0.0015),95)*1000), max=float(np.abs(sd-0.0015).max()*1000)),
  edge_mm=dict(orig_max=float(eo.max()*1000), orig_min_maxedge=float(eo.min()*1000), new_max=float(ef.max()*1000)),
  growth=dict(p50=float(np.percentile(growth,50)), p99=float(np.percentile(growth,99)), max=float(growth.max()),
              n_gt2=int((growth > 2).sum())),
  bad_tris=bad, weld=weld,
  rim=dict(verts=int(len(rim_v)), track_err_mm=dict(p50=float(np.percentile(rim_track_err,50)*1000), p95=float(np.percentile(rim_track_err,95)*1000), max=float(rim_track_err.max()*1000))))
res['gate'] = dict(growth_max_le_2=float(growth.max()) <= 2.0, bad_zero=bad == 0,
                   anchor_p95_le_0p5=float(np.percentile(np.abs(sd-0.0015),95)*1000) <= 0.5,
                   inside_zero=int(inside.sum()) == 0)
res['gate']['PASS'] = all(res['gate'].values())
print(json.dumps(res, indent=1))
json.dump(res, open(f'{W}/dome-gate-welded.json', 'w'), indent=1)
