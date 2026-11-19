"""Afro refit v2 build:
(1) NEW DOME by construction: subset of her closed head-patch triangulation whose
    verts sit on/above the hairline track, offset +1.5mm along patch normals.
    Rim = patch boundary next to the track. Born fitted — no placement/drag.
(2) MASS RESHAPE: per-component (curl tube) warp in head frame — silhouette
    pulled in per height band (taper below h=0 toward neck/shoulders), crown
    lowered, local curl offsets slightly compacted (curl geometry preserved).
Output GLB: prim0 = new dome (head-skinned), prim1 = reshaped mass (positions
patched in place; everything else byte-identical to source afro).
Positions written in GLB-local frame (= composed body frame - delta)."""
import sys, json, struct
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')
from hairfit_lib import load_glb, accessor, node_worlds

HF = '/home/hatch/workspace/_hair-fit-20261109'
OUT = '/home/hatch/workspace/_afro-refit-20261110/work/megami-hair-angel-afro-REFIT2.glb'
S = np.load(f'{HF}/scripts/head_closed.npz')
HEAD, UP, FWD, SIDE = S['head'], S['up'], S['fwd'], S['side']
pv, pt, pvn = S['verts'], S['tris'], S['vnormals']
TR = np.load(f'{HF}/tmp/afro-track.npz'); track, track_az = TR['track'], TR['track_az']

def frame(P):
    rel = P - HEAD
    return rel @ SIDE, rel @ UP, rel @ FWD
def interp_periodic(x, xp, fp):
    o = np.argsort(xp); xp, fp = xp[o], fp[o]
    xp3 = np.concatenate([xp-360, xp, xp+360]); fp3 = np.concatenate([fp, fp, fp])
    return np.interp(x, xp3, fp3)

tx, th, tz = frame(track)
px, ph, pz = frame(pv)
paz = np.degrees(np.arctan2(px, pz))
track_h = interp_periodic(paz, track_az, th)
above = (ph - track_h) >= -0.004
face_ok = above[pt].all(axis=1)
faces = pt[face_ok]
used = np.unique(faces)
remap = -np.ones(len(pv), int); remap[used] = np.arange(len(used))
new_faces = remap[faces]
vn = pvn[used]; vn = vn / np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
# GATE-1 FIX v2: HeadSurf.query's normal is still an interpolation of the kit
# VERTEX normals, which are discontinuous at the patch's kit seams (front-centre
# sliver tris: 0.4mm edges, normals pointing in unrelated directions -> growth
# 7.37, 22 verts inside). The TRUE surface normal of the patch is the one its
# own triangulation defines: area-weighted face normals, sign-oriented by the
# stored normals, averaged across coincident seam verts (weld groups) so the
# offset direction field is continuous across seams. Placement = the vert's own
# surface point (patch verts lie ON the surface, sd p50 0.00mm) + true
# normal x 1.5mm. Construction, not a drag refit.
_tv = pv[pt]
_fn = np.cross(_tv[:, 1] - _tv[:, 0], _tv[:, 2] - _tv[:, 0])
_fa = np.linalg.norm(_fn, axis=1)
_fn = _fn / np.maximum(_fa, 1e-15)[:, None]
_flip = np.einsum('ij,ij->i', _fn, pvn[pt[:, 0]]) < 0
_fn[_flip] *= -1
_nacc = np.zeros_like(pv)
for _k in range(3):
    np.add.at(_nacc, pt[:, _k], _fn * _fa[:, None])
# weld groups: verts within 0.25mm share one averaged normal
from scipy.spatial import cKDTree
_pairs = cKDTree(pv).query_pairs(0.00025)
_par = list(range(len(pv)))
def _find(a):
    while _par[a] != a:
        _par[a] = _par[_par[a]]; a = _par[a]
    return a
for _a, _b in _pairs:
    _ra, _rb = _find(_a), _find(_b)
    if _ra != _rb:
        _par[_ra] = _rb
_roots = np.array([_find(i) for i in range(len(pv))])
_gsum = np.zeros_like(pv); _gcnt = np.zeros(len(pv))
np.add.at(_gsum, _roots, _nacc); np.add.at(_gcnt, _roots, 1.0)
_ntrue = _gsum[_roots] / np.maximum(_gcnt[_roots], 1)[:, None]
_ntrue /= np.maximum(np.linalg.norm(_ntrue, axis=1, keepdims=True), 1e-12)
print(f'weld: {len(_pairs)} coincident pairs, {len(np.unique(_roots))} groups for {len(pv)} verts')
# GATE-1 FIX v3 (the brief's prescribed construction, iterated): the front-
# centre patch region is a crumpled fold (verts 0.3mm apart, sheets layered
# <1.5mm) — any single-pass normal offset inherits it (v1: growth 7.37/22 in;
# v2 face-normal: 6.08/16 in). A true offset surface is the fixed point of
# p = nearest_surface_point(p) + surface_normal(p) x 1.5mm: iterate the
# HeadSurf query to convergence. Fold verts snap onto the OUTERMOST sheet's
# offset surface; the dome is born as one clean sheet at exactly 1.5mm.
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')
from headsurf import HeadSurf
_hs = HeadSurf()
_p = pv[used] + _ntrue[used] * 0.0015
for _it in range(6):
    _sd, _q, _n, _in = _hs.query(_p)
    _p = _q + _n * 0.0015
    print(f'offset iter {_it}: sd mm p50 {np.percentile(_sd,50)*1000:.3f} min {_sd.min()*1000:.3f} max {_sd.max()*1000:.3f} inside {int(_in.sum())} max|sd-1.5| {np.abs(_sd-0.0015).max()*1000:.3f}mm')
dome_comp = _p
vn = _n
print(f'dome: {len(used)} verts, {len(new_faces)} tris (patch {len(pv)}v/{len(pt)}t)')
# rim = boundary edges of the subset
E = np.sort(np.concatenate([new_faces[:, [0,1]], new_faces[:, [1,2]], new_faces[:, [2,0]]]), axis=1)
Eu, Ec = np.unique(E, axis=0, return_counts=True)
rim_v = np.unique(Eu[Ec == 1])
dx, dh, dz = frame(dome_comp)
rim_track_err = np.abs(dh[rim_v] - interp_periodic(np.degrees(np.arctan2(dx[rim_v], dz[rim_v])), track_az, th))
print(f'dome rim: {len(rim_v)} verts, |rim h - track h| p50 {np.percentile(rim_track_err,50)*1000:.1f}mm p95 {np.percentile(rim_track_err,95)*1000:.1f}mm max {rim_track_err.max()*1000:.1f}mm')

# ---------------- mass reshape ----------------
raw, g, bo, bl = load_glb(f'{HF}/glb/megami-hair-angel-afro.glb')
buf = raw[bo:bo+bl]
worlds = node_worlds(g); n2i = {n.get('name'): i for i, n in enumerate(g['nodes'])}
delta = HEAD - worlds[n2i['head']][:3, 3]
prims = g['meshes'][0]['primitives']
mass_local = accessor(g, buf, prims[1]['attributes']['POSITION']).astype(np.float64)
mass = mass_local + delta
lab = np.load('/home/hatch/workspace/_collision-20261109/work-afro/comp_prim1.npz')['lab']
assert len(lab) == len(mass)
mx, mh, mz = frame(mass)
# per-component centroids in head frame
nc = lab.max() + 1
cnt = np.bincount(lab).astype(float)
cx = np.bincount(lab, mx) / cnt; ch = np.bincount(lab, mh) / cnt; cz = np.bincount(lab, mz) / cnt
cr = np.hypot(cx, cz)
def band_scale(h):
    # silhouette radial scale by height band (smooth via interp on knots)
    knots_h = [-0.22, -0.10, 0.0, 0.05, 0.13, 0.20, 0.27]
    knots_s = [0.52, 0.58, 0.66, 0.72, 0.78, 0.82, 0.84]
    return np.interp(h, knots_h, knots_s)
def band_cap(h):
    knots_h = [-0.22, -0.10, 0.0, 0.05, 0.13, 0.27]
    knots_c = [0.105, 0.125, 0.145, 0.152, 0.162, 0.168]
    return np.interp(h, knots_h, knots_c)
s = band_scale(ch)
inner = 0.90 + 0.10 * np.clip((cr - 0.07) / 0.05, 0, 1)  # inner shell follows cap tighter
s = s * inner
r_new = np.minimum(cr * s, band_cap(ch))
ratio = np.where(cr > 1e-9, r_new / np.maximum(cr, 1e-9), 1.0)
ch_new = np.where(ch > 0.119, 0.119 + (ch - 0.119) * 0.70, ch)
ccx, ccz = cx * ratio, cz * ratio
# local offsets compacted slightly (curl shape preserved)
ox, oh, oz = mx - cx[lab], mh - ch[lab], mz - cz[lab]
nx = ccx[lab] + ox * 0.92; nh = ch_new[lab] + oh * 0.88; nz = ccz[lab] + oz * 0.92
mass_new = HEAD + nx[:, None] * SIDE + nh[:, None] * UP + nz[:, None] * FWD
stats = {}
for nm, (X, H, Z) in [('before', (mx, mh, mz)), ('after', (nx, nh, nz))]:
    stats[nm] = dict(x_half_mm=float(np.abs(X).max()*1000), h_min_mm=float(H.min()*1000),
                     h_max_mm=float(H.max()*1000), r_max_mm=float(np.hypot(X, Z).max()*1000))
print(json.dumps(stats, indent=1))

# ---------------- write GLB ----------------
gg = json.loads(json.dumps(g))
binbuf = bytearray(buf)
def append_accessor(arr, comp_type, typ, with_minmax=False):
    data = arr.tobytes()
    pad = (4 - len(binbuf) % 4) % 4; binbuf.extend(b'\x00' * pad)
    off = len(binbuf); binbuf.extend(data)
    pad2 = (4 - len(binbuf) % 4) % 4; binbuf.extend(b'\x00' * pad2)
    bv_i = len(gg['bufferViews']); gg['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(data)})
    acc = {'bufferView': bv_i, 'componentType': comp_type, 'count': len(arr), 'type': typ}
    if with_minmax:
        acc['min'] = arr.min(axis=0).tolist(); acc['max'] = arr.max(axis=0).tolist()
    gg['accessors'].append(acc)
    return len(gg['accessors']) - 1

dome_local = (dome_comp - delta).astype(np.float32)
skin = g['skins'][0]; joint_names = [g['nodes'][j].get('name') for j in skin['joints']]
head_joint = joint_names.index('head')
joints = np.zeros((len(used), 4), np.uint16); joints[:, 0] = head_joint
weights = np.zeros((len(used), 4), np.float32); weights[:, 0] = 1.0
a_pos = append_accessor(dome_local, 5126, 'VEC3', True)
a_nor = append_accessor(vn.astype(np.float32), 5126, 'VEC3')
a_joi = append_accessor(joints, 5123, 'VEC4')
a_wei = append_accessor(weights, 5126, 'VEC4')
idx_type = 5125 if len(used) > 65535 else 5123
a_idx = append_accessor(new_faces.astype(np.uint32 if idx_type == 5125 else np.uint16).reshape(-1), idx_type, 'SCALAR')
gg['meshes'][0]['primitives'][0] = {'attributes': {'POSITION': a_pos, 'NORMAL': a_nor, 'JOINTS_0': a_joi, 'WEIGHTS_0': a_wei},
                                   'indices': a_idx, 'material': prims[0].get('material', 0), 'mode': 4}
# mass positions patched in place
a2 = gg['accessors'][gg['meshes'][0]['primitives'][1]['attributes']['POSITION']]
bv2 = gg['bufferViews'][a2['bufferView']]
start = bv2.get('byteOffset', 0) + a2.get('byteOffset', 0)
nf = (mass_new - delta).astype(np.float32)
binbuf[start:start + a2['count'] * 12] = nf.tobytes()
a2['min'] = nf.min(axis=0).tolist(); a2['max'] = nf.max(axis=0).tolist()
gg['buffers'][0]['byteLength'] = len(binbuf)
new_json = json.dumps(gg, separators=(',', ':')).encode()
nj = new_json + b' ' * ((4 - len(new_json) % 4) % 4)
out = bytearray()
out += b'glTF' + struct.pack('<II', 2, 12 + 8 + len(nj) + 8 + len(binbuf))
out += struct.pack('<I', len(nj)) + b'JSON' + nj
out += struct.pack('<I', len(binbuf)) + b'BIN\x00' + bytes(binbuf)
open(OUT, 'wb').write(bytes(out))
print('wrote', OUT, len(out))
json.dump({'dome': {'verts': int(len(used)), 'tris': int(len(new_faces)), 'rim_verts': int(len(rim_v)),
                    'rim_track_err_mm': {'p50': float(np.percentile(rim_track_err,50)*1000), 'p95': float(np.percentile(rim_track_err,95)*1000), 'max': float(rim_track_err.max()*1000)}},
           'mass': stats, 'delta': delta.tolist()},
          open('/home/hatch/workspace/_afro-refit-20261110/work/build-stats.json', 'w'), indent=1)
np.savez('/home/hatch/workspace/_afro-refit-20261110/work/dome.npz', verts=dome_comp, tris=new_faces, rim=rim_v)
