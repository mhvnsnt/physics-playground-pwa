import json, struct, sys
import numpy as np


def parse(f):
    d = open(f, 'rb').read()
    ln = struct.unpack('<I', d[12:16])[0]
    j = json.loads(d[20:20 + ln])
    off = 20 + ln
    bln = struct.unpack('<I', d[off:off + 4])[0]
    return j, d[off + 8:off + 8 + bln]


CT = {5126: ('f', 4), 5123: ('H', 2), 5121: ('B', 1), 5125: ('I', 4), 5122: ('h', 2), 5120: ('b', 1)}


def acc(j, binb, ai):
    a = j['accessors'][ai]
    bv = j['bufferViews'][a['bufferView']]
    start = (bv.get('byteOffset') or 0) + (a.get('byteOffset') or 0)
    code, esz = CT[a['componentType']]
    tn = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
    stride = bv.get('byteStride')
    if stride and stride != tn * esz:
        raw = np.frombuffer(binb, dtype=np.uint8, count=stride * a['count'], offset=start).reshape(a['count'], stride)
        return raw[:, :tn * esz].copy().view(np.dtype(code).newbyteorder('<')).reshape(a['count'], tn)
    arr = np.frombuffer(binb, dtype=np.dtype(code).newbyteorder('<'), count=a['count'] * tn, offset=start)
    return arr.reshape(a['count'], tn) if tn > 1 else arr


def trs_matrix(t, r, s):
    x, y, z, w = [float(v) for v in r]
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    T = np.eye(4)
    T[:3, :3] = R @ np.diag([float(v) for v in s])
    T[:3, 3] = [float(v) for v in t]
    return T


def slerp(q0, q1, a):
    d = float(np.dot(q0, q1))
    if d < 0:
        q1 = -q1
        d = -d
    if d > 0.9995:
        q = q0 + a * (q1 - q0)
        return q / np.linalg.norm(q)
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th)
    return (np.sin((1 - a) * th) / s) * q0 + (np.sin(a * th) / s) * q1


def sample(j, binb, anim, tsec):
    out = {}
    for ch in anim['channels']:
        smp = anim['samplers'][ch['sampler']]
        times = acc(j, binb, smp['input']).astype(float)
        vals = acc(j, binb, smp['output']).astype(float)
        path = ch['target']['path']
        node = ch['target']['node']
        if tsec <= times[0]:
            v = vals[0]
        elif tsec >= times[-1]:
            v = vals[-1]
        else:
            i = int(np.searchsorted(times, tsec)) - 1
            a = (tsec - times[i]) / (times[i + 1] - times[i])
            if path == 'rotation':
                v = slerp(vals[i], vals[i + 1], a)
            else:
                v = vals[i] * (1 - a) + vals[i + 1] * a
        out.setdefault(node, {})[path] = v
    return out


def worlds_at(j, posed):
    parent = {}
    for i, n in enumerate(j['nodes']):
        for c in n.get('children', []):
            parent[c] = i
    cache = {}

    def world(i):
        if i in cache:
            return cache[i]
        n = j['nodes'][i]
        ov = posed.get(i, {})
        if 'matrix' in n and not ov:
            T = np.array(n['matrix'], dtype=float).reshape(4, 4).T
        else:
            t = ov.get('translation', n.get('translation', [0, 0, 0]))
            r = ov.get('rotation', n.get('rotation', [0, 0, 0, 1]))
            s = ov.get('scale', n.get('scale', [1, 1, 1]))
            T = trs_matrix(t, r, s)
        if i in parent:
            T = world(parent[i]) @ T
        cache[i] = T
        return T

    return {i: world(i) for i in range(len(j['nodes']))}


if __name__ == '__main__':
    f, clipname, tsec = sys.argv[1], sys.argv[2], float(sys.argv[3])
    meshes_wanted = sys.argv[4].split(',') if len(sys.argv) > 4 else []
    j, binb = parse(f)
    anim = next(a for a in j['animations'] if a['name'] == clipname)
    posed = sample(j, binb, anim, tsec)
    W = worlds_at(j, posed)
    name2idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
    for bn in ('arm_stretch.l', 'forearm_stretch.l', 'thigh_stretch.l', 'head.x'):
        if bn in name2idx:
            d = W[name2idx[bn]][:3, :3] @ np.array([0.0, 1.0, 0.0])
            print(bn, 'posed Y-dir:', [round(float(v), 3) for v in d / np.linalg.norm(d)],
                  'head:', [round(float(v), 3) for v in W[name2idx[bn]][:3, 3]])
    for i, n in enumerate(j['nodes']):
        if 'mesh' not in n or 'skin' not in n:
            continue
        nm = j['meshes'][n['mesh']].get('name') or n.get('name')
        if meshes_wanted and n.get('name') not in meshes_wanted and nm not in meshes_wanted:
            continue
        skin = j['skins'][n['skin']]
        ibms = acc(j, binb, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        M = np.array([W[jn] @ ibms[k] for k, jn in enumerate(skin['joints'])])
        prim = j['meshes'][n['mesh']]['primitives'][0]
        P = acc(j, binb, prim['attributes']['POSITION']).astype(float)
        J = acc(j, binb, prim['attributes']['JOINTS_0']).astype(int)
        Wt = acc(j, binb, prim['attributes']['WEIGHTS_0']).astype(float)
        MW = M[J] * Wt[:, :, None, None]
        S = MW.sum(axis=1)
        Ph = np.concatenate([P, np.ones((len(P), 1))], axis=1)
        out = np.einsum('vij,vj->vi', S, Ph)[:, :3]
        print(n.get('name'), 'posed bounds X %.2f..%.2f Y %.2f..%.2f Z %.2f..%.2f' % (
            out[:, 0].min(), out[:, 0].max(), out[:, 1].min(), out[:, 1].max(), out[:, 2].min(), out[:, 2].max()))
    print('POSE_EVAL_DONE')
