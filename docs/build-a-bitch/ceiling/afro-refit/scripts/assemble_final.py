"""Assemble FINAL afro GLB: gate-passing WELDED dome + banked mass reshape.
Mass reshape code is verbatim from build_refit.py (head-frame bands; it never
touched dome verts). GLB writing identical to build_refit.py: prim0 replaced
(new dome, head-skinned), prim1 positions patched in place, all else from the
source afro GLB. Output: work/megami-hair-angel-afro-REFIT-FINAL.glb"""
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
mass_new = HEAD + nx[:, None] * SIDE + nh[:, None] * UP + nz[:, None] * FWD
stats = {}
for nm, (X, H, Z) in [('before', (mx, mh, mz)), ('after', (nx, nh, nz))]:
    stats[nm] = dict(x_half_mm=float(np.abs(X).max()*1000), h_min_mm=float(H.min()*1000),
                     h_max_mm=float(H.max()*1000), r_max_mm=float(np.hypot(X, Z).max()*1000))
print(json.dumps(stats, indent=1))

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

# ---------------- verify: mass bytes == attempt C GLB mass; dome == npz ----------------
raw2, g2, bo2, bl2 = load_glb(OUT)
buf2 = raw2[bo2:bo2+bl2]
p2 = accessor(g2, buf2, g2['meshes'][0]['primitives'][1]['attributes']['POSITION'])
rawC, gC, boC, blC = load_glb(f'{W}/megami-hair-angel-afro-REFIT2.glb')
bufC = rawC[boC:boC+blC]
pC = accessor(gC, bufC, gC['meshes'][0]['primitives'][1]['attributes']['POSITION'])
mass_same = bool(np.array_equal(p2, pC))
d2 = accessor(g2, buf2, g2['meshes'][0]['primitives'][0]['attributes']['POSITION'])
dome_err = float(np.abs(d2.astype(np.float64) - (dome_comp - delta)).max())
print(f'mass identical to attempt C GLB: {mass_same}; dome GLB vs npz max err {dome_err*1000:.4f} mm')
assert mass_same and dome_err < 1e-6
json.dump({'glb': OUT, 'bytes': len(out), 'sha256': sha,
           'dome': {'verts': int(len(dome_comp)), 'tris': int(len(new_faces)), 'gate': 'PASS (work/dome-gate-welded.json)'},
           'mass': stats, 'mass_identical_to_attemptC_glb': mass_same, 'delta': delta.tolist()},
          open(f'{W}/build-stats-final.json', 'w'), indent=1)
print('wrote work/build-stats-final.json')
