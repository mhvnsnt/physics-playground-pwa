#!/usr/bin/env python3
"""Offline full-prim metric: tongue vs prim3 (teeth rows, both) + prim2 (lips)
as whole-mesh solids via majority-parity — the same solid model that decodes
f210_t0 (38 inside verts) and the f244 baseline. prim7 tongue overlaps prim3's
own mouth-cavity verts by construction, so prim7 is NOT a collider here; the
teeth/lip obstructions are prim3+prim2 exactly."""
import json, sys
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/_mouth-tongue-physics-20261109/work/src2')
import surf
W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
VS = json.load(open(W + '/vert_sets_physics.json'))

def A(d): return np.array(d, dtype=np.float64).reshape(-1, 3)

def weld_tri(pos, idx):
    key = np.round(pos, 6)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    F = inv[idx.reshape(-1, 3)]
    keep = np.array([len(set(f)) == 3 for f in F])
    return F[keep]

def edges_of(F):
    E = set()
    for a, b, c in F:
        for x, y in ((a, b), (b, c), (c, a)):
            E.add((int(min(x, y)), int(max(x, y))))
    return np.array(sorted(E))

def frame_metric_full(T, TF, prim_pos, prim3_F, prim2_F):
    out = {}
    tot_v = 0; tot_s = 0; worst = 0.0; contact = 0
    for name, F, P in (('prim3_teeth', prim3_F, prim_pos[3]), ('prim2_lips', prim2_F, prim_pos[2])):
        inside = surf.point_parity_grid(P, F, T)
        pen = int(inside.sum())
        d, cp, fi = surf.tri_closest(P, F, T)
        dep = np.where(inside, d, 0.0)
        E = edges_of(TF)
        P0 = T[E[:, 0]]; P1 = T[E[:, 1]]
        cross = surf.segment_mesh_crossings(P0, P1, P, F)
        spen = 0
        for ei, ts in enumerate(cross):
            bounds = np.concatenate([[0.0], ts, [1.0]])
            for si in range(len(bounds) - 1):
                tm_ = 0.5 * (bounds[si] + bounds[si + 1])
                if tm_ <= 0 or tm_ >= 1: continue
                mid = P0[ei] + tm_ * (P1[ei] - P0[ei])
                if surf.point_parity_grid(P, F, mid[None])[0]:
                    ss = np.linspace(bounds[si], bounds[si + 1], 5)
                    pts = P0[ei][None] + ss[:, None] * (P1[ei] - P0[ei])[None]
                    dd, _, _ = surf.tri_closest(P, F, pts)
                    worst = max(worst, float(dd.max())); spen += 1
                    break
        tot_v += pen; tot_s += spen
        worst = max(worst, float(dep.max()) * 1000 if pen else 0.0)
        contact += int(((~inside) & (d <= 0.0005)).sum())
        out[name] = dict(pen=pen, seg_pen=spen, worst_mm=round(float(dep.max()) * 1000, 2) if pen else 0.0)
    out.update(total_pen=tot_v, total_seg_pen=tot_s, worst_mm=round(worst if worst > 5 else worst, 2),
               contact=contact, PASS=(tot_v == 0 and tot_s == 0))
    return out

