"""Explore: where are the sub-3mm sliver tris in the dome subset + full patch?
Define the crumple weld region from data. Read-only."""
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
faces = pt[above[pt].all(axis=1)]  # dome subset, same order as build/gate

def edges_of(T):
    return np.sort(np.concatenate([T[:, [0,1]], T[:, [1,2]], T[:, [2,0]]]), axis=1)
def maxedges(Vv, Tt):
    a = np.linalg.norm(Vv[Tt[:,0]]-Vv[Tt[:,1]], axis=1)
    b = np.linalg.norm(Vv[Tt[:,1]]-Vv[Tt[:,2]], axis=1)
    c = np.linalg.norm(Vv[Tt[:,2]]-Vv[Tt[:,0]], axis=1)
    return np.maximum(np.maximum(a,b),c), np.minimum(np.minimum(a,b),c)

me_sub, _ = maxedges(pv, faces)
sliver_sub = me_sub < 0.003
print(f'dome subset: {len(faces)} tris, slivers (maxedge<3mm): {int(sliver_sub.sum())}')
sv = np.unique(faces[sliver_sub])
sx, sh, sz = frame(pv[sv])
print(f'sliver verts: {len(sv)}  box x {sx.min()*1000:.1f}..{sx.max()*1000:.1f}  h {sh.min()*1000:.1f}..{sh.max()*1000:.1f}  z {sz.min()*1000:.1f}..{sz.max()*1000:.1f} mm')

me_all, _ = maxedges(pv, pt)
sliver_all = me_all < 0.003
print(f'full patch: {len(pt)} tris, slivers: {int(sliver_all.sum())}')
av = np.unique(pt[sliver_all])
ax, ah, az = frame(pv[av])
print(f'full-patch sliver verts: {len(av)}  box x {ax.min()*1000:.1f}..{ax.max()*1000:.1f}  h {ah.min()*1000:.1f}..{ah.max()*1000:.1f}  z {az.min()*1000:.1f}..{az.max()*1000:.1f} mm')
# are all full-patch slivers inside the dome-subset sliver box (padded)?
pad = 0.002
inbox = (ax >= sx.min()-pad) & (ax <= sx.max()+pad) & (ah >= sh.min()-pad) & (ah <= sh.max()+pad) & (az >= sz.min()-pad) & (az <= sz.max()+pad)
print(f'full-patch sliver verts inside subset-sliver box (+2mm pad): {int(inbox.sum())}/{len(av)}')
# short edges (<3mm) in full patch: endpoints box
E = edges_of(pt)
el = np.linalg.norm(pv[E[:,0]]-pv[E[:,1]], axis=1)
short = E[el < 0.003]
print(f'full patch unique edges: {len(E)}, short (<3mm): {len(short)}')
sp = pv[np.unique(short)]
sx2, sh2, sz2 = frame(sp)
print(f'short-edge verts: {len(sp)}  box x {sx2.min()*1000:.1f}..{sx2.max()*1000:.1f}  h {sh2.min()*1000:.1f}..{sh2.max()*1000:.1f}  z {sz2.min()*1000:.1f}..{sz2.max()*1000:.1f} mm')
# how many patch verts inside that box total
bx = (px >= sx2.min()) & (px <= sx2.max()) & (ph >= sh2.min()) & (ph <= sh2.max()) & (pz >= sz2.min()) & (pz <= sz2.max())
print(f'patch verts inside short-edge box: {int(bx.sum())}')
tris_in_box = bx[pt].all(axis=1)
print(f'patch tris fully inside short-edge box: {int(tris_in_box.sum())}, their maxedge p50 {np.percentile(me_all[tris_in_box],50)*1000:.2f}mm')
json.dump({'subset_slivers': int(sliver_sub.sum()), 'subset_sliver_verts': int(len(sv)),
           'box_mm': {'x': [float(sx2.min()*1000), float(sx2.max()*1000)], 'h': [float(sh2.min()*1000), float(sh2.max()*1000)], 'z': [float(sz2.min()*1000), float(sz2.max()*1000)]},
           'patch_verts_in_box': int(bx.sum()), 'patch_tris_in_box': int(tris_in_box.sum())},
          open('/home/hatch/workspace/_afro-refit-20261110/work/sliver-explore.json','w'), indent=1)
