# LANE 3 — derive_pairing2.py (supersedes derive_pairing.py's GN trilateration)
# Derives the TRUE mapping tet tongue_surface_vert_ids (slots) -> prim-7 local
# vertex indices, by DIRECT snap-distance assignment + Hungarian optimisation.
#
# WHY v2: v1 (per-slot Gauss-Newton trilateration + nearest vert) left
# duplicates (3 locals claimed twice), several slots with ~1mm residuals, and
# 4 diverged slots — the snap data is only consistent to ~1mm on some slots
# (probably the tet was built from a slightly different Adri export), so a
# point estimate per slot is too fragile. v2 uses the FULL snap constraints
# as the assignment cost, which is far more discriminating:
#   cost(slot s, vert j) = sum_i | |posB[j] - p_i| - d_i |
# over the slot's snapped nodes (p_i rest positions, d_i recorded distances).
# The TRUE vert satisfies every snapped distance (~0.01mm each); a neighbour
# 2mm away fails each by ~1mm. Hungarian (scipy linear_sum_assignment)
# gives the globally optimal BIJECTIVE assignment (no duplicates by
# construction). 1-node slots are intrinsically weak (one constraint) and
# are flagged LOW-CONFIDENCE when the best/second-best cost gap is small;
# fit_bones.py masks low-confidence slots. 0-node slots are unpaired.
import struct, json
import numpy as np
from collections import defaultdict
from scipy.optimize import linear_sum_assignment

WORK = '/home/hatch/workspace/_honeybebou-newmodel-20261117/tongue'
GLB = '/home/hatch/workspace/_honeybebou-face-20261117/render/hook-www/Adri.glb'
TET = '/home/hatch/workspace/_hook-fsmp-test-20261117/tongue/w8w9/adri-tongue-tet.json'
OUT = WORK + '/surf_pairing.json'
C = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])
def t2b(p): return np.array([p[0], -p[2], p[1]])

with open(GLB, 'rb') as f:
    struct.unpack('<III', f.read(12))
    clen, ctype = struct.unpack('<II', f.read(8))
    js = json.loads(f.read(clen))
    blen, btype = struct.unpack('<II', f.read(8))
    bindata = f.read(blen)
def ra(ai):
    acc = js['accessors'][ai]; bv = js['bufferViews'][acc['bufferView']]
    off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    return np.array(struct.unpack_from('<' + 'f' * (acc['count'] * 3), bindata, off)).reshape((acc['count'], 3))
prims = js['meshes'][0]['primitives']
p7 = prims[7]
posB = np.array([t2b(p) for p in ra(p7['attributes']['POSITION']).astype(float)])  # (1061,3) Blender
tet = json.load(open(TET))
nodes = np.array(tet['nodes'])
ids = tet['tongue_surface_vert_ids']
byslot = defaultdict(list)
for ni, (vid, d) in enumerate(tet['surface_snap']):
    byslot[vid].append((ni, d))

slots = []       # slot indices with >=1 node
slot_nodes = []  # per slot: (pts (n,3), ds (n,))
for slot, vid in enumerate(ids):
    entries = byslot.get(vid, [])
    if not entries:
        continue
    slots.append(slot)
    slot_nodes.append((np.array([nodes[ni] for ni, _ in entries]),
                       np.array([d for _, d in entries])))
print(f'{len(slots)} slots with >=1 snapped node (of 143)')
# cost matrix (n_slots, 1061): sum_i | |posB[j]-p_i| - d_i |  (metres)
nS = len(slots)
cost = np.zeros((nS, 1061))
for si, (pts, ds) in enumerate(slot_nodes):
    # (1061, n) distances
    D = np.linalg.norm(posB[:, None, :] - pts[None, :, :], axis=2)
    cost[si] = np.abs(D - ds[None, :]).sum(axis=1)
row, col = linear_sum_assignment(cost)
pairing = []
# second-best gap per slot (confidence): best cost vs best cost excluding assigned vert
for si, slot in enumerate(slots):
    vid = ids[slot]
    j = int(col[list(row).index(si)]) if si in row else None
    # row index in `row` array: find position
    pos = int(np.where(row == si)[0][0])
    j = int(col[pos])
    cbest = float(cost[si, j])
    others = np.delete(cost[si], j)
    c2 = float(others.min())
    n_nodes = len(slot_nodes[si][0])
    # per-node max mismatch at the assigned vert
    pts, ds = slot_nodes[si]
    per_node = np.abs(np.linalg.norm(posB[j] - pts, axis=1) - ds) * 1000
    conf = 'high' if (cbest * 1000 < 0.5 and (c2 - cbest) * 1000 > 0.5) else 'low'
    if n_nodes == 1:
        conf = 'low'  # one constraint can never identify a vert uniquely
    pairing.append({'slot': slot, 'vid': vid, 'local': j, 'n_nodes': n_nodes,
                    'cost_sum_mm': round(cbest * 1000, 4),
                    'cost_second_mm': round(c2 * 1000, 4),
                    'per_node_max_mm': round(float(per_node.max()), 4),
                    'confidence': conf, 'method': 'hungarian-snap-distance'})
# unpaired (0-node) slots
paired_slots = set(slots)
for slot, vid in enumerate(ids):
    if slot not in paired_slots:
        pairing.append({'slot': slot, 'vid': vid, 'local': None, 'n_nodes': 0,
                        'cost_sum_mm': None, 'cost_second_mm': None,
                        'per_node_max_mm': None, 'confidence': 'none',
                        'method': 'unpaired-zero-snap'})
pairing.sort(key=lambda p: p['slot'])
locs = [p['local'] for p in pairing if p['local'] is not None]
print(f'resolved {len(locs)}/143; distinct locals: {len(set(locs))} (bijective by construction)')
hi = [p for p in pairing if p['confidence'] == 'high']
lo = [p for p in pairing if p['confidence'] == 'low']
print(f'high-confidence: {len(hi)}; low-confidence: {len(lo)}')
print('high-conf cost_sum_mm: max %.4f  median %.4f' % (
    max(p['cost_sum_mm'] for p in hi), float(np.median([p['cost_sum_mm'] for p in hi]))))
print('low-conf slots:', [(p['slot'], p['n_nodes'], p['cost_sum_mm'], p['cost_second_mm']) for p in lo])
json.dump({'pairing': pairing}, open(OUT, 'w'), indent=1)
print('wrote', OUT)
