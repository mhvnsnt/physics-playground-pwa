"""Repair the served-Megami quantization defect (P1 resume #2).

Defect: the served Megami GLB's mesh POSITIONs were quantized into [-1,1]
(KHR_mesh_quantization) with NO compensation anywhere (mesh nodes: no
transform; IBMs: scale 1.0), so the mesh renders as a [-1,1]^3 blob that does
not align to its skeleton at rest. Kiriko proves the correct pattern: each
mesh gets its own skin whose IBMs carry that mesh's dequant compensation.

Repair (Kiriko pattern, byte-preserving except skins/IBMs): split the single
skin into one skin per mesh (24 skins). For mesh m with dequant map
A_m = uniform scale s_m + translation t_m (fitted exactly against
Megami-drivable-plain.glb, median NN error <=0.35 mm — see
dequant_fit_final.json), set IBM'_m = IBM @ A_m. Morph deltas, JOINTS_0,
WEIGHTS_0, materials, textures, skeleton, nodes and animations are untouched;
morph deltas get the uniform scale automatically through IBM'.

Usage: repair_mesh.py <in.glb> <out.glb>
"""
import json, struct, sys
import numpy as np

sys.path.insert(0, '/home/hatch/workspace/_proof-quality-upgrade-20261116/p1-megami-repair')
from scope_check import GLB

FIT = json.load(open('/home/hatch/workspace/_proof-quality-upgrade-20261116/p1-megami-repair/dequant_fit_final.json'))

def main():
    src, dst = sys.argv[1], sys.argv[2]
    g = GLB(src); js = g.js
    # verify mesh inventory matches the fit
    names = [m.get('name') for m in js['meshes']]
    assert len(names) == 24, f'expected 24 meshes, got {len(names)}'
    for mi, name in enumerate(names):
        assert FIT[str(mi)]['name'] == name, f'mesh {mi} name mismatch: {FIT[str(mi)]["name"]!r} vs {name!r}'
    assert len(js['skins']) == 1, f'expected 1 skin, got {len(js["skins"])}'
    sk0 = js['skins'][0]
    ibm = g.acc(sk0['inverseBindMatrices']).reshape(-1, 4, 4)
    ibm = np.transpose(ibm, (0, 2, 1))  # column-major -> row-major
    assert ibm.shape == (54, 4, 4), ibm.shape
    # mesh node -> mesh index
    node_mesh = {}
    for ni, n in enumerate(js['nodes']):
        if 'mesh' in n:
            node_mesh[ni] = n['mesh']
    assert len(node_mesh) == 24, f'expected 24 mesh nodes, got {len(node_mesh)}'

    # read original BIN bytes (buffer 0) verbatim
    raw = open(src, 'rb').read()
    ln = struct.unpack('<I', raw[12:16])[0]
    off = 20 + ln
    bln = struct.unpack('<I', raw[off:off + 4])[0]
    binb = bytearray(raw[off + 8:off + 8 + bln])
    assert len(binb) == js['buffers'][0]['byteLength'], (len(binb), js['buffers'][0]['byteLength'])

    new_skins = []
    for mi in range(24):
        f = FIT[str(mi)]
        s = float(f['scale']); t = np.array(f['translation'], float)
        A = np.eye(4); A[:3, :3] = np.eye(3) * s; A[:3, 3] = t
        ibm_new = ibm @ A  # row-major (54,4,4)
        # store column-major float32, appended raw (uncompressed) to BIN
        data = np.transpose(ibm_new, (0, 2, 1)).astype('<f4').tobytes()
        while len(binb) % 4:
            binb.append(0)
        boff = len(binb)
        binb.extend(data)
        js['bufferViews'].append({'buffer': 0, 'byteOffset': boff, 'byteLength': len(data)})
        js['accessors'].append({'bufferView': len(js['bufferViews']) - 1,
                                'componentType': 5126, 'count': 54, 'type': 'MAT4'})
        acc_idx = len(js['accessors']) - 1
        skin = {'name': f"{names[mi]} skin", 'joints': list(sk0['joints']),
                'inverseBindMatrices': acc_idx}
        if 'skeleton' in sk0:
            skin['skeleton'] = sk0['skeleton']
        new_skins.append(skin)
    js['skins'] = new_skins
    # point each mesh node at its own skin
    for ni, mi in node_mesh.items():
        js['nodes'][ni]['skin'] = mi
    js['buffers'][0]['byteLength'] = len(binb)
    # write GLB
    jb = json.dumps(js, separators=(',', ':')).encode()
    while len(jb) % 4:
        jb += b' '
    while len(binb) % 4:
        binb.append(0)
    total = 12 + 8 + len(jb) + 8 + len(binb)
    with open(dst, 'wb') as fh:
        fh.write(struct.pack('<III', 0x46546C67, 2, total))
        fh.write(struct.pack('<II', len(jb), 0x4E4F534A)); fh.write(jb)
        fh.write(struct.pack('<II', len(binb), 0x004E4942)); fh.write(binb)
    print(f'REPAIRED {src} -> {dst} (+{len(binb) - bln} B BIN, 24 skins)')

if __name__ == '__main__':
    main()
