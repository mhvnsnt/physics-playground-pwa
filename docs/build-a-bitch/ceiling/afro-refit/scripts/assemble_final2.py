"""Assemble FINAL afro GLB v2: gate-passing WELDED dome + banked mass reshape
+ CLEARANCE FLOOR (successor-#3 Defect-A fix).

The banked reshape scales component centroids toward the head AXIS; its
inner/bottom tubes landed inside the head/neck (bind floor 3.87% vs v1
0.63%). Fix: after the banked reshape (parameters verbatim), every vert's
horizontal radius is floored at R_skin(h, az) + 10mm, where R_skin is the
v5 body's own bind-surface radius binned by height (5mm) x azimuth (15deg),
max-filter smoothed. Only verts that would sit inside/under the clearance
move; the outer silhouette is numerically identical to the banked reshape.
Output overwrites work/megami-hair-angel-afro-REFIT-FINAL.glb (the unfloored
assembly is preserved as ...-REFIT-FINAL-a.glb by the caller)."""
import sys, json, struct, hashlib
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')
from hairfit_lib import load_glb, accessor, node_worlds

HF = '/home/hatch/workspace/_hair-fit-20261109'
W = '/home/hatch/workspace/_afro-refit-20261110/work'
OUT = f'{W}/megami-hair-angel-afro-REFIT-FINAL.glb'
S = np.load(f'{HF}/scripts/head_closed.npz')
HEAD, UP, FWD, SIDE = S['head'], S['up'], S['fwd'], S['side']
def frame(P):
    rel = P - HEAD
    return rel @ SIDE, rel @ UP, rel @ FWD

# ---------------- directional skin-radius floor (SDF, head frame) ----------------
# Table built by scripts/floor_table.mjs from the BodySDF: per (h, az) cell,
# exit radius of the FIRST inside segment along the frame-horizontal ray =
# the axis-connected body surface. (Two earlier attempts — raw body verts,
# then last-crossing world-frame rays — were poisoned by stray prims/blobs;
# the silhouette assert caught both before any GLB was written.)
FT = json.load(open(f'{W}/floor-table.json'))
FHS = np.array(FT['hs'])                       # descending 0.165 .. -0.305
FAZ = np.array(FT['azs'], dtype=float)         # 0..355 step 5
FR = np.array(FT['R'])                         # (len(hs), len(azs))
CLEAR = 0.010
def floor_r(h, az_deg):
    fi = np.clip((FHS[0] - h) / 0.005, 0, len(FHS) - 1.001)
    i0 = fi.astype(int); fh = fi - i0
    fj = (az_deg % 360) / 5.0
    j0 = fj.astype(int) % len(FAZ); fj = fj - np.floor(fj)
    j1 = (j0 + 1) % len(FAZ); i1 = np.minimum(i0 + 1, len(FHS) - 1)
    top = FR[i0, j0] * (1 - fj) + FR[i0, j1] * fj
    bot = FR[i1, j0] * (1 - fj) + FR[i1, j1] * fj
    return (top * (1 - fh) + bot * fh) + CLEAR
print(f'floor table: {FR.shape}, radius range {FR.min()*1000:.0f}..{FR.max()*1000:.0f}mm + {CLEAR*1000:.0f}mm clearance')

D = np.load(f'{W}/dome-welded.npz')
dome_comp, new_faces, vn = D['verts'], D['tris'], D['normals']
print(f'welded dome: {len(dome_comp)} verts, {len(new_faces)} tris')

# ---------------- mass reshape (verbatim from build_refit.py) ----------------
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
nc = lab.max() + 1
cnt = np.bincount(lab).astype(float)
cx = np.bincount(lab, mx) / cnt; ch = np.bincount(lab, mh) / cnt; cz = np.bincount(lab, mz) / cnt
cr = np.hypot(cx, cz)
def band_scale(h):
    knots_h = [-0.22, -0.10, 0.0, 0.05, 0.13, 0.20, 0.27]
    knots_s = [0.52, 0.58, 0.66, 0.72, 0.78, 0.82, 0.84]
    return np.interp(h, knots_h, knots_s)
def band_cap(h):
    knots_h = [-0.22, -0.10, 0.0, 0.05, 0.13, 0.27]
    knots_c = [0.105, 0.125, 0.145, 0.152, 0.162, 0.168]
    return np.interp(h, knots_h, knots_c)
s = band_scale(ch)
inner = 0.90 + 0.10 * np.clip((cr - 0.07) / 0.05, 0, 1)
s = s * inner
r_new = np.minimum(cr * s, band_cap(ch))
ratio = np.where(cr > 1e-9, r_new / np.maximum(cr, 1e-9), 1.0)
ch_new = np.where(ch > 0.119, 0.119 + (ch - 0.119) * 0.70, ch)
ccx, ccz = cx * ratio, cz * ratio
ox, oh, oz = mx - cx[lab], mh - ch[lab], mz - cz[lab]
nx = ccx[lab] + ox * 0.92; nh = ch_new[lab] + oh * 0.88; nz = ccz[lab] + oz * 0.92
stats_before = dict(x_half_mm=float(np.abs(nx).max()*1000), h_min_mm=float(nh.min()*1000),
                    h_max_mm=float(nh.max()*1000), r_max_mm=float(np.hypot(nx, nz).max()*1000))
# ---------------- clearance floor ----------------
rv = np.hypot(nx, nz)
azv = np.degrees(np.arctan2(nx, nz))
fl = floor_r(nh, azv)
lift = rv < fl
scale = np.where(lift & (rv > 1e-6), fl / np.maximum(rv, 1e-6), 1.0)
nx = nx * scale; nz = nz * scale
print(f'floor lifted {int(lift.sum())} verts ({lift.mean()*100:.2f}%), lift amount p50 {np.percentile((fl-rv)[lift],50)*1000:.1f}mm p95 {np.percentile((fl-rv)[lift],95)*1000:.1f}mm max {(fl-rv)[lift].max()*1000:.1f}mm')
stats = {}
for nm, (X, H, Z) in [('banked', (ccx[lab] + ox * 0.92, ch_new[lab] + oh * 0.88, ccz[lab] + oz * 0.92)), ('floored', (nx, nh, nz))]:
    stats[nm] = dict(x_half_mm=float(np.abs(X).max()*1000), h_min_mm=float(H.min()*1000),
                     h_max_mm=float(H.max()*1000), r_max_mm=float(np.hypot(X, Z).max()*1000))
print(json.dumps(stats, indent=1))
assert abs(stats['floored']['r_max_mm'] - stats_before['r_max_mm']) < 1.0, 'silhouette changed!'
assert (fl - rv)[lift].max() < 0.100, f'floor lift too large: {(fl - rv)[lift].max()*1000:.0f}mm'
mass_new = HEAD + nx[:, None] * SIDE + nh[:, None] * UP + nz[:, None] * FWD

# ---------------- write GLB (same writer as build_refit.py) ----------------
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
joints = np.zeros((len(dome_comp), 4), np.uint16); joints[:, 0] = head_joint
weights = np.zeros((len(dome_comp), 4), np.float32); weights[:, 0] = 1.0
a_pos = append_accessor(dome_local, 5126, 'VEC3', True)
a_nor = append_accessor(vn.astype(np.float32), 5126, 'VEC3')
a_joi = append_accessor(joints, 5123, 'VEC4')
a_wei = append_accessor(weights, 5126, 'VEC4')
idx_type = 5125 if len(dome_comp) > 65535 else 5123
a_idx = append_accessor(new_faces.astype(np.uint32 if idx_type == 5125 else np.uint16).reshape(-1), idx_type, 'SCALAR')
gg['meshes'][0]['primitives'][0] = {'attributes': {'POSITION': a_pos, 'NORMAL': a_nor, 'JOINTS_0': a_joi, 'WEIGHTS_0': a_wei},
                                   'indices': a_idx, 'material': prims[0].get('material', 0), 'mode': 4}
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
sha = hashlib.sha256(bytes(out)).hexdigest()
print('wrote', OUT, len(out), 'sha256', sha)
json.dump({'glb': OUT, 'bytes': len(out), 'sha256': sha,
           'dome': {'verts': int(len(dome_comp)), 'tris': int(len(new_faces)), 'gate': 'PASS (work/dome-gate-welded.json)'},
           'mass': stats, 'floor': {'lifted_verts': int(lift.sum()), 'clearance_mm': CLEAR * 1000},
           'delta': delta.tolist()},
          open(f'{W}/build-stats-final.json', 'w'), indent=1)
print('wrote work/build-stats-final.json')
