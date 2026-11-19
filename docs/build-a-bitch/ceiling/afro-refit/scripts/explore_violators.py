"""Pin the weld region from data: per-tri growth of attempt C dome vs original
subset; violators (growth>2) bbox; one-ring expansion bbox. Read-only."""
import sys, json
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')

HF = '/home/hatch/workspace/_hair-fit-20261109'
S = np.load(f'{HF}/scripts/head_closed.npz')
HEAD, UP, FWD, SIDE = S['head'], S['up'], S['fwd'], S['side']
pv, pt = S['verts'], S['tris']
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
faces = pt[above[pt].all(axis=1)]
D = np.load('/home/hatch/workspace/_afro-refit-20261110/work/dome.npz')
V, T = D['verts'], D['tris']
assert len(faces) == len(T)
# dome tris are remap[faces]: dome tri i uses dome verts remapped from faces[i]'s
# patch verts in first-appearance order. Rebuild the same remap to align.
used = np.unique(faces)
remap = -np.ones(len(pv), int); remap[used] = np.arange(len(used))
assert (remap[faces] == T).all(), 'tri alignment mismatch'
orig_pos = pv[faces]               # (ntri,3,3) original positions per dome tri
new_pos = V[T]
def maxedges(P):
    a = np.linalg.norm(P[:,0]-P[:,1], axis=1); b = np.linalg.norm(P[:,1]-P[:,2], axis=1); c = np.linalg.norm(P[:,2]-P[:,0], axis=1)
    return np.maximum(np.maximum(a,b),c)
eo, ef = maxedges(orig_pos), maxedges(new_pos)
growth = ef / np.maximum(eo, 1e-9)
viol = growth > 2.0
print(f'violators: {int(viol.sum())}, growth max {growth.max():.2f}')
vv = np.unique(faces[viol])
vx, vh, vz = frame(pv[vv])
print(f'violator verts: {len(vv)}  box x {vx.min()*1000:.1f}..{vx.max()*1000:.1f}  h {vh.min()*1000:.1f}..{vh.max()*1000:.1f}  z {vz.min()*1000:.1f}..{vz.max()*1000:.1f} mm')
print(f'violator orig maxedges: p50 {np.percentile(eo[viol],50)*1000:.2f} max {eo[viol].max()*1000:.2f} mm')
# one-ring: patch verts sharing an edge with a violator vert
E = np.sort(np.concatenate([pt[:, [0,1]], pt[:, [1,2]], pt[:, [2,0]]]), axis=1)
Eu = np.unique(E, axis=0)
ring = set(vv.tolist())
for a, b in Eu:
    if a in ring or b in ring:
        ring.add(int(a)); ring.add(int(b))
ring = np.array(sorted(ring))
rx, rh, rz = frame(pv[ring])
print(f'one-ring verts: {len(ring)}  box x {rx.min()*1000:.1f}..{rx.max()*1000:.1f}  h {rh.min()*1000:.1f}..{rh.max()*1000:.1f}  z {rz.min()*1000:.1f}..{rz.max()*1000:.1f} mm')
# tris (full patch) touching ring verts inside ring box
json.dump({'violators': int(viol.sum()), 'viol_verts': int(len(vv)),
           'viol_box_mm': {'x': [float(vx.min()*1000), float(vx.max()*1000)], 'h': [float(vh.min()*1000), float(vh.max()*1000)], 'z': [float(vz.min()*1000), float(vz.max()*1000)]},
           'ring_verts': int(len(ring)),
           'ring_box_mm': {'x': [float(rx.min()*1000), float(rx.max()*1000)], 'h': [float(rh.min()*1000), float(rh.max()*1000)], 'z': [float(rz.min()*1000), float(rz.max()*1000)]}},
          open('/home/hatch/workspace/_afro-refit-20261110/work/violator-region.json','w'), indent=1)
print('wrote work/violator-region.json')
