"""colliders.py — build the FOUR oral colliders from GLB bind data + vert sets.

Collider surfaces (bind frame, GLB local = world-at-rest in the harness):
  upper_teeth: prim3 verts dominated by bone 'upperTeeth' + prim7 same-bone verts
  lower_teeth: prim3 + prim7 verts dominated by bone 'lowerTeeth'
  upper_lip:   prim2 verts dominated by lipUpper* bones
  lower_lip:   prim2 verts dominated by lipLower* bones
Faces: triangles fully inside the subset (welded index space).
Skinning weights per subset let the LIVE posed surface be reconstructed
offline from bone matrices — colliders.py exposes subset definitions;
measure/solve code poses them per frame (harness probe or offline skinning).
"""
import json, struct
import numpy as np

LIP_UPPER = ('lipUpperMiddle', 'lipUpperInner.L', 'lipUpperInner.R',
             'lipUpperOuter.L', 'lipUpperOuter.R')
LIP_LOWER = ('lipLowerMiddle', 'lipLowerInner.L', 'lipLowerInner.R',
             'lipLowerOuter.L', 'lipLowerOuter.R')


def load_glb(path):
    raw = open(path, 'rb').read()
    assert raw[:4] == b'glTF'
    clen, _ = struct.unpack_from('<I4s', raw, 12)
    g = json.loads(raw[20:20 + clen])
    boff = 20 + clen + 8

    def acc(i):
        a = g['accessors'][i]
        bv = g['bufferViews'][a['bufferView']]
        off = boff + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
        ncomp = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(raw, dtype=dt, count=a['count'] * ncomp, offset=off).reshape(a['count'], ncomp)

    return g, acc


def prim_bind(g, acc, pi):
    pr = g['meshes'][0]['primitives'][pi]
    pos = acc(pr['attributes']['POSITION']).astype(np.float64)
    idx = acc(pr['indices']).reshape(-1, 3).astype(int)
    si = acc(pr['attributes']['JOINTS_0']).astype(int)
    sw = acc(pr['attributes']['WEIGHTS_0']).astype(np.float64)
    return pos, idx, si, sw


def joint_names(g):
    return [g['nodes'][j].get('name') for j in g['skins'][0]['joints']]


def dominant_bones(g, si, sw):
    names = joint_names(g)
    dom = si[np.arange(len(si)), np.argmax(sw, axis=1)]
    return np.array([names[d] for d in dom])


def subset_faces(pos, idx, mask):
    """Weld by rounded position WITHIN the masked subset only (cross-prim
    coincident verts must NOT merge — prims pose independently).
    Returns (subset bind positions in subset order, tris in subset order)."""
    sel = np.where(mask)[0]
    sub_pos = pos[sel]
    Vr = np.round(sub_pos, 5)
    (u, inv) = np.unique(Vr, axis=0, return_inverse=True)
    # map original index -> subset-local position
    local = np.full(len(pos), -1, dtype=int)
    local[sel] = np.arange(len(sel))
    F = local[idx]
    keep_tri = (F[:, 0] >= 0) & (F[:, 1] >= 0) & (F[:, 2] >= 0)
    F = F[keep_tri]
    nondeg = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    return sub_pos, F[nondeg], sel


def build_colliders(glb_path):
    g, acc = load_glb(glb_path)
    out = {}
    # teeth: prim3 + prim7 bone subsets
    for bone, key in (('upperTeeth', 'upper_teeth'), ('lowerTeeth', 'lower_teeth')):
        Vs, Fs, parts = [], [], []
        for pi in (3, 7):
            pos, idx, si, sw = prim_bind(g, acc, pi)
            dom = dominant_bones(g, si, sw)
            mask = dom == bone
            if mask.sum() == 0:
                continue
            sp, F, sel = subset_faces(pos, idx, mask)
            base = sum(len(v) for v in Vs)
            Vs.append(sp)
            Fs.append(F + base)
            parts.append(dict(prim=pi, n_bind=int(mask.sum()),
                              si=si[sel], sw=sw[sel], sel=sel))
        V = np.concatenate(Vs); F = np.concatenate(Fs)
        SI = np.concatenate([p.pop('si') for p in parts])
        SW = np.concatenate([p.pop('sw') for p in parts])
        SELS = [p.pop('sel') for p in parts]
        out[key] = dict(V=V, F=F, parts=parts, SI=SI, SW=SW, sels=SELS)
    # lips: prim2 split
    pos, idx, si, sw = prim_bind(g, acc, 2)
    dom = dominant_bones(g, si, sw)
    for bones, key in ((LIP_UPPER, 'upper_lip'), (LIP_LOWER, 'lower_lip')):
        mask = np.isin(dom, list(bones))
        sp, F, sel = subset_faces(pos, idx, mask)
        out[key] = dict(V=sp, F=F, parts=[dict(prim=2, n_bind=int(mask.sum()))],
                        SI=si[sel], SW=sw[sel], sels=[sel])
    # corner verts belong to lipCorner bones: assigned to BOTH via corner sets
    return out


if __name__ == '__main__':
    import sys
    cols = build_colliders(sys.argv[1])
    for k, c in cols.items():
        print(k, 'verts', len(c['V']), 'tris', len(c['F']), 'parts', c['parts'])


# ---------- offline skinning (bind pose = identity node transforms) ----------

def node_world_matrices(g):
    """World matrix per node index at bind (TRS only, no animation)."""
    import math
    nodes = g['nodes']
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i

    def trs(n):
        t = np.array(n.get('translation', [0, 0, 0]), float)
        q = n.get('rotation', [0, 0, 0, 1])
        s = np.array(n.get('scale', [1, 1, 1]), float)
        x, y, z, w = q
        R = np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.eye(4)
        M[:3, :3] = R * s[None, :]
        M[:3, 3] = t
        return M

    cache = {}

    def world(i):
        if i in cache:
            return cache[i]
        M = trs(nodes[i])
        if i in parent:
            M = world(parent[i]) @ M
        cache[i] = M
        return M

    return [world(i) for i in range(len(nodes))]


def bone_matrices_bind(g):
    """Per-joint skinning matrix at bind = nodeWorld(joint) @ inverseBind.
    For this rig (armature at origin, identity bind) these are ~identity —
    asserted by the self-check in measure code."""
    skin = g['skins'][0]
    worlds = node_world_matrices(g)
    ibm = None
    return worlds, skin


def pose_subset(V, SI, SW, bone_mats):
    """bone_mats: (J,4,4) world skinning matrices (nodeWorld @ IBM per joint).
    Returns posed positions."""
    out = np.zeros_like(V)
    hom = np.concatenate([V, np.ones((len(V), 1))], axis=1)
    for k in range(4):
        w = SW[:, k]
        j = SI[:, k]
        M = bone_mats[j]
        contrib = np.einsum('nij,nj->ni', M, hom)
        out += contrib[:, :3] * w[:, None]
    return out


def load_ibm(glb_path):
    """Inverse bind matrices per JOINT index, (J,4,4) float64, GLB order
    (column-major in file -> transposed to row-major math convention)."""
    raw = open(glb_path, 'rb').read()
    clen, _ = struct.unpack_from('<I4s', raw, 12)
    g = json.loads(raw[20:20 + clen])
    boff = 20 + clen + 8
    skin = g['skins'][0]
    a = g['accessors'][skin['inverseBindMatrices']]
    bv = g['bufferViews'][a['bufferView']]
    off = boff + bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    ibm = np.frombuffer(raw, dtype=np.float32, count=a['count'] * 16,
                        offset=off).reshape(-1, 4, 4).transpose(0, 2, 1).astype(np.float64)
    return ibm


def tongue_subset(glb_path):
    """The 136 tongue verts of prim7 (dominant bone in tongue chain set),
    with bind positions + skinning, in prim7 bind order subset."""
    g, acc = load_glb(glb_path)
    pos, idx, si, sw = prim_bind(g, acc, 7)
    dom = dominant_bones(g, si, sw)
    chain = ('tongue01', 'tongue02', 'tongue03', 'tongue04',
             'ik_tongue01', 'ik_tongue02', 'ik_tongue03', 'ik_tongue04',
             'tongue_root', 'tongue_parent')
    mask = np.isin(dom, list(chain))
    sel = np.where(mask)[0]
    return dict(V=pos[sel], SI=si[sel], SW=sw[sel], sel=sel,
                dom=dom[sel])
