import sys, json
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_hair-fit-20261109/scripts')
from hairfit_lib import load_glb, accessor, node_worlds

HF = '/home/hatch/workspace/_hair-fit-20261109'
S = np.load(f'{HF}/scripts/head_closed.npz')
HEAD, UP, FWD, SIDE = S['head'], S['up'], S['fwd'], S['side']
patch_v, patch_t = S['verts'], S['tris']
TR = np.load(f'{HF}/tmp/afro-track.npz'); track, track_az = TR['track'], TR['track_az']
BS = np.load(f'{HF}/scripts/bodyscalp.npz')

def head_frame(P):
    rel = P - HEAD
    return rel @ SIDE, rel @ UP, rel @ FWD  # x=side, h=up, z=fwd

out = {}
# --- head patch measurements ---
px, ph, pz = head_frame(patch_v)
out['head_patch'] = dict(n=int(len(patch_v)), x_halfwidth_mm=float(np.abs(px).max()*1000),
    h_min_mm=float(ph.min()*1000), h_max_mm=float(ph.max()*1000),
    z_fwd_mm=float(pz.max()*1000), z_back_mm=float(pz.min()*1000))
# scalp width/depth at hairline-ish heights
for hlo, hhi, name in [(0.03,0.06,'temple_band'),(0.08,0.11,'front_band'),(0.13,0.17,'upper'),(0.17,0.22,'crown')]:
    m = (ph>=hlo)&(ph<hhi)
    if m.sum()>10:
        out[f'head_{name}'] = dict(n=int(m.sum()), x_half_mm=float(np.abs(px[m]).max()*1000),
            z_range_mm=[float(pz[m].min()*1000), float(pz[m].max()*1000)])
# track profile
tx, th, tz = head_frame(track)
out['track'] = dict(n=int(len(track)), h_by_az={f'{a:.0f}': float(h*1000) for a,h in zip(track_az, th)},
    h_min_mm=float(th.min()*1000), h_max_mm=float(th.max()*1000))
# bodyscalp boundary: bottom ring
bs_keys = list(BS.keys()); out['bodyscalp_keys'] = bs_keys
print('bodyscalp keys', bs_keys)
for k in bs_keys:
    a = BS[k]
    print(k, a.shape, a.dtype, a.reshape(-1)[:3] if a.size else None)

# --- afro source, composed into body frame via head-joint delta (hairfit convention) ---
raw, g, bo, bl = load_glb(f'{HF}/glb/megami-hair-angel-afro.glb')
buf = raw[bo:bo+bl]
worlds = node_worlds(g); n2i = {n.get('name'): i for i,n in enumerate(g['nodes'])}
delta = HEAD - worlds[n2i['head']][:3,3]
print('afro delta', delta)
prims = g['meshes'][0]['primitives']
for pi, pr in enumerate(prims):
    pos = accessor(g, buf, pr['attributes']['POSITION']).astype(np.float64) + delta
    x, h, z = head_frame(pos)
    az = np.degrees(np.arctan2(x, z))
    d = dict(n=int(len(pos)), x_half_mm=float(np.abs(x).max()*1000), h_min_mm=float(h.min()*1000),
             h_max_mm=float(h.max()*1000), z_range_mm=[float(z.min()*1000), float(z.max()*1000)])
    # per-region silhouette: radial horizontal distance from head axis per sector/h band
    r = np.hypot(x, z)
    regs = {}
    for nm, m in [('front', z>0.05), ('back', z<-0.05), ('sideR', x>0.08), ('sideL', x<-0.08), ('low_h<0.05', h<0.05), ('mid_0.05-0.13', (h>=0.05)&(h<0.13)), ('crown_>0.13', h>=0.13)]:
        if m.sum():
            regs[nm] = dict(n=int(m.sum()), r_max_mm=float(r[m].max()*1000), x_half_mm=float(np.abs(x[m]).max()*1000))
    d['regions'] = regs
    out[f'afro_prim{pi}'] = d
    if pi == 0:  # dome rim = boundary-ish low verts
        low = h < 0.0
        d['rim_below_h0'] = int(low.sum())
# head surface radial profile per azimuth at track height for oversize comparison
print(json.dumps(out, indent=1))
json.dump(out, open('/home/hatch/workspace/_afro-refit-20261110/work/measurements.json','w'), indent=1)
