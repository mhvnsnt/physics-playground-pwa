import json, struct, sys
import numpy as np

sys.path.insert(0, '.')
from pose_eval import parse, worlds_at, trs_matrix  # noqa: E402


def compose_local(j, W, node_idx, parent_idx):
    L = np.linalg.inv(W[parent_idx]) @ W[node_idx]
    # decompose (uniform scale expected)
    s = np.linalg.norm(L[:3, 0])
    R = L[:3, :3] / s
    # rotation matrix -> quaternion (x, y, z, w)
    tr = np.trace(R)
    if tr > 0:
        S = np.sqrt(tr + 1.0) * 2
        w = 0.25 * S
        x = (R[2, 1] - R[1, 2]) / S
        y = (R[0, 2] - R[2, 0]) / S
        z = (R[1, 0] - R[0, 1]) / S
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        S = np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        w = (R[2, 1] - R[1, 2]) / S
        x = 0.25 * S
        y = (R[0, 1] + R[1, 0]) / S
        z = (R[0, 2] + R[2, 0]) / S
    elif R[1, 1] > R[2, 2]:
        S = np.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        w = (R[0, 2] - R[2, 0]) / S
        x = (R[0, 1] + R[1, 0]) / S
        y = 0.25 * S
        z = (R[1, 2] + R[2, 1]) / S
    else:
        S = np.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        w = (R[1, 0] - R[0, 1]) / S
        x = (R[0, 2] + R[2, 0]) / S
        y = (R[1, 2] + R[2, 1]) / S
        z = 0.25 * S
    q = np.array([x, y, z, w])
    q = q / np.linalg.norm(q)
    return L[:3, 3], q, s


src, dst, parent_name = sys.argv[1], sys.argv[2], sys.argv[3]
targets = sys.argv[4].split(',')
j, binb = parse(src)
binb = bytearray(binb)
name2idx = {n.get('name'): i for i, n in enumerate(j['nodes'])}
W = worlds_at(j, {})
pi = name2idx[parent_name]
for tname in targets:
    ti = name2idx[tname]
    t, q, s = compose_local(j, W, ti, pi)
    node = j['nodes'][ti]
    node.pop('matrix', None)
    node['translation'] = [float(v) for v in t]
    node['rotation'] = [float(v) for v in q]
    node['scale'] = [float(s)] * 3
    # detach from scene roots / old parent
    for sc in j['scenes']:
        if ti in sc['nodes']:
            sc['nodes'].remove(ti)
    for n in j['nodes']:
        if 'children' in n and ti in n['children']:
            n['children'].remove(ti)
    j['nodes'][pi].setdefault('children', []).append(ti)
    print('reparented', tname, 'under', parent_name, 'local t=', [round(float(v), 4) for v in t], 's=', round(float(s), 4))
# verify worlds unchanged
W2 = worlds_at(j, {})
for tname in targets:
    ti = name2idx[tname]
    d = np.abs(W2[ti] - W[ti]).max()
    print('world preserved', tname, 'max dev %.2e' % d)
js = json.dumps(j, separators=(',', ':')).encode()
pad = (4 - len(js) % 4) % 4
js += b' ' * pad
out = b'glTF' + struct.pack('<II', 2, 12 + 8 + len(js) + 8 + len(binb))
out += struct.pack('<I', len(js)) + b'JSON' + js
out += struct.pack('<I', len(binb)) + b'BIN\x00' + bytes(binb)
open(dst, 'wb').write(out)
print('wrote', dst, len(out))
