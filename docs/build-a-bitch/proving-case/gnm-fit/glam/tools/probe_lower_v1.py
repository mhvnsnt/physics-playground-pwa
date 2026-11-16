"""Probe the v1 lower geometry inside lashes_glam_v5seat.npz:
station structure, per-station strand direction jitter, tip scatter,
and eyeball-surface penetration (the fleck/sawtooth mechanisms).
Assembly order in the v5 npz: R upper (2450), R lower (150),
L upper (2450), L lower (150). Lower station = 3 verts (base, mid, tip).
"""
import sys, json
sys.path.insert(0, '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm')
sys.path.insert(0, '/home/hatch/workspace/_gnmfit2-20261109/work')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/build')
sys.path.insert(0, '/home/hatch/workspace/_gnmglam-20261109/work/lashseat')
import numpy as np
from matched_camera_gate import load_container, forward, barycentric_points
from matched_camera_gate_v2 import place_eyeballs


def nearest_on_mesh(P, V, tri_idx):
    """(nearest_pts, dists, tri_ids) — Ericson RTCD 5.1.5, per-point loop."""
    A = V[tri_idx[:, 0]]; B = V[tri_idx[:, 1]]; Cc = V[tri_idx[:, 2]]
    AB, AC = B - A, Cc - A
    d00 = np.einsum('ij,ij->i', AB, AB); d01 = np.einsum('ij,ij->i', AB, AC)
    d11 = np.einsum('ij,ij->i', AC, AC)
    den = d00 * d11 - d01 * d01
    den = np.where(den == 0, 1e-30, den)
    best_d = np.full(len(P), 1e18); best_p = np.zeros_like(P); best_t = np.zeros(len(P), int)
    for i, p in enumerate(P):
        AP = p - A
        d20 = np.einsum('ij,ij->i', AP, AB); d21 = np.einsum('ij,ij->i', AP, AC)
        v = np.clip((d11 * d20 - d01 * d21) / den, 0, 1)
        w = np.clip((d00 * d21 - d01 * d20) / den, 0, 1 - v)
        cand = A + AB * v[:, None] + AC * w[:, None]
        dd = np.linalg.norm(cand - p, axis=1)
        k = int(np.argmin(dd))
        best_d[i] = dd[k]; best_p[i] = cand[k]; best_t[i] = k
    return best_p, best_d, best_t

C = '/home/hatch/workspace/_gnmfit-20261109/stage/docs/build-a-bitch/tools/gnm/assets/gnm_head_web.bin'
P3 = '/home/hatch/workspace/_gnmcomposite-20261109/repo/docs/build-a-bitch/proving-case/gnm-fit/angel-fernandez-gnm-params-v3.json'
meta, S = load_container(C)
idv = json.load(open(P3))['gnm']['identity']['coefficients']
template = forward(meta, S)
fitted = forward(meta, S, identity=idv)
placed, _off = place_eyeballs(fitted, template, S)
lm = barycentric_points(S, placed)
tris_all = S['triangles'].astype(np.int64)
comp = S['component_id'].astype(int).ravel()

d = np.load('/home/hatch/workspace/_gnmglam-20261109/work/lashseat/lashes_glam_v5seat.npz')
V, T = d['verts'].astype(np.float64), d['tris'].astype(np.int64)
IRIS_D = 0.015027025495692441

slices = {'R': (2450, 2600, 2), 'L': (5050, 5200, 1)}  # builder R eye sits at x<0 -> eyeball comp 2; L -> comp 1
out = {}
for side, (a, b, ball_comp) in slices.items():
    lv = V[a:b]
    n_st = len(lv) // 3
    base, mid, tip = lv[0::3], lv[1::3], lv[2::3]
    strand = tip - base
    ln = np.linalg.norm(strand, axis=1)
    dirs = strand / np.maximum(ln, 1e-12)[:, None]
    # adjacent-station direction change (deg) — the zigzag driver
    cosang = np.clip((dirs[:-1] * dirs[1:]).sum(1), -1, 1)
    ang = np.degrees(np.arccos(cosang))
    # tip scatter: distance of each tip from a smoothed tip curve (5-pt mean)
    k = 5
    sm = np.stack([tip[max(0, i - k // 2):i + k // 2 + 1].mean(0) for i in range(n_st)])
    scatter = np.linalg.norm(tip - sm, axis=1)
    # eyeball penetration: signed distance to ball component surface
    btris = tris_all[(comp[tris_all] == ball_comp).all(1)]
    ball_v = placed
    npts, cents, tidx = nearest_on_mesh(lv, ball_v, btris)
    tri_c = ball_v[btris].mean(1)
    ball_c = tri_c.mean(0)
    signs = np.empty(len(lv))
    for i, v in enumerate(lv):
        tri = btris[tidx[i]]
        n = np.cross(ball_v[tri[1]] - ball_v[tri[0]], ball_v[tri[2]] - ball_v[tri[0]])
        n /= (np.linalg.norm(n) + 1e-12)
        if n @ (tri_c[tidx[i]] - ball_c) < 0:
            n = -n
        signs[i] = np.sign((v - ball_v[tri[0]]) @ n)
    signed = cents * signs
    # tris straddling the surface (some verts in, some out) = clipped flecks
    lt = T[(T >= a).all(1) & (T < b).all(1)] - a
    straddle = 0
    for t in lt:
        s = signed[t]
        if s.min() < 0 < s.max():
            straddle += 1
    out[side] = {
        'stations': int(n_st),
        'strand_len_mm': {'min': float(ln.min() * 1000), 'med': float(np.median(ln) * 1000),
                          'max': float(ln.max() * 1000), 'max_iris': float(ln.max() / IRIS_D)},
        'adjacent_dir_change_deg': {'med': float(np.median(ang)), 'p90': float(np.percentile(ang, 90)),
                                    'max': float(ang.max())},
        'tip_scatter_mm': {'med': float(np.median(scatter) * 1000), 'p90': float(np.percentile(scatter, 90) * 1000),
                           'max': float(scatter.max() * 1000)},
        'ball_signed_mm': {'inside_verts': int((signed < 0).sum()), 'of': int(len(lv)),
                           'min': float(signed.min() * 1000), 'med': float(np.median(signed) * 1000)},
        'straddling_tris': int(straddle), 'lower_tris': int(len(lt)),
    }
print(json.dumps(out, indent=1))
