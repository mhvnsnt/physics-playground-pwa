"""measure_core.py — the zero-tolerance collision metric (margin 0).

Inputs per frame are POSED positions straight from the harness probe
(prim2/prim3/prim7 full geometry + the named vert sets), so the metric
measures exactly what renders.

Colliders (posed subsets assembled from the prims by bind-order rows):
  upper_teeth / lower_teeth: prim3+prim7 verts whose dominant bind bone is
    upperTeeth / lowerTeeth; faces = bind tris fully inside the subset.
  upper_lip / lower_lip: prim2 verts by lip bone groups; same face rule.

Tests:
  TEETH (tooth crowns are closed solids in the welded mesh): a tongue vert
    PENETRATES iff ray-parity places it inside the teeth mesh; its depth =
    distance to the surface. Margin 0: inside by any amount counts.
  LIPS (the lip mesh is a sheet WITH thickness — inner and outer walls):
    a tongue vert PENETRATES iff ray-parity places it inside the closed
    lip sheet solid; depth likewise. A vert that passed through and out
    the front wall is outside the solid: not penetrating — that is the
    tongue exiting over the lip, which is the required behaviour.
  DRAPE CONTACT: tongue verts OUTSIDE a collider but within 0.5 mm of its
    surface = resting contact (reported; the visible slide over teeth/lip).

Frame verdict: PASS iff all four pen counts are 0. Report names the worst
frame by (total pen, worst depth). No floors, no medians hiding worst.
"""
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import surf


def assemble(cols, posed):
    """posed: {prim: (N,3) world}. Returns {key: (V, F)} world surfaces."""
    out = {}
    for key, c in cols.items():
        Vs = []
        for part, sel in zip(c['parts'], c['sels']):
            Vs.append(posed[part['prim']][sel])
        out[key] = (np.concatenate(Vs), c['F'])
    return out


def frame_metrics(tongue_w, tongue_F, cols_w):
    """EXACT tests, margin 0:
    VERT: point inside a collider solid iff majority-parity (3 axis rays).
    FACE/EDGE: tongue edges (from tongue_F) — interior spans computed from
      exact mesh crossings along the edge + midpoint parity; a span counts
      as penetration with depth = max distance-to-surface over the span.
    Depth of a penetrating vert = its distance to the collider surface.
    Contact = vert outside, within 0.5 mm of the surface."""
    out = {}
    E = set()
    for a, b, c in tongue_F:
        for x, y in ((a, b), (b, c), (c, a)):
            E.add((min(x, y), max(x, y)))
    E = np.array(sorted(E))
    P0 = tongue_w[E[:, 0]]; P1 = tongue_w[E[:, 1]]
    keys = ('upper_teeth', 'lower_teeth', 'upper_lip', 'lower_lip')
    for key in keys:
        V, F = cols_w[key]
        d, cp, fi = surf.tri_closest(V, F, tongue_w)
        inside = surf.point_parity_grid(V, F, tongue_w)
        # edge interior spans
        cross = surf.segment_mesh_crossings(P0, P1, V, F)
        seg_pen = 0; seg_worst = 0.0; seg_rows = []; seg_detail = {}
        for ei, ts in enumerate(cross):
            bounds = np.concatenate([[0.0], ts, [1.0]])
            pen_here = False
            for si in range(len(bounds) - 1):
                tm_ = 0.5 * (bounds[si] + bounds[si + 1])
                if tm_ <= 0 or tm_ >= 1:
                    continue
                mid = P0[ei] + tm_ * (P1[ei] - P0[ei])
                if surf.point_parity_grid(V, F, mid[None])[0]:
                    ss = np.linspace(bounds[si], bounds[si + 1], 5)
                    pts = P0[ei][None] + ss[:, None] * (P1[ei] - P0[ei])[None]
                    dd, cps, _ = surf.tri_closest(V, F, pts)
                    k = int(np.argmax(dd))
                    seg_worst = max(seg_worst, float(dd.max()))
                    seg_detail[ei] = (pts[k], cps[k], float(dd[k]))
                    pen_here = True
            if pen_here:
                seg_pen += 1; seg_rows.append(ei)
        out[key] = dict(
            pen=int(inside.sum()), pen_rows=np.where(inside)[0],
            worst_depth_mm=float(d[inside].max() * 1000) if inside.any() else 0.0,
            seg_pen=int(seg_pen), seg_pen_idx=np.array(seg_rows), seg_detail=seg_detail,
            seg_worst_mm=float(seg_worst * 1000),
            contact=int(((~inside) & (d < 0.0005)).sum()),
            contact_rows=np.where((~inside) & (d < 0.0005))[0],
            min_dist_mm=float(d.min() * 1000),
            d=d, cp=cp, inside=inside, edges=E)
    out['total_pen'] = sum(out[k]['pen'] for k in keys)
    out['total_seg_pen'] = sum(out[k]['seg_pen'] for k in keys)
    out['worst_depth_mm'] = max([out[k]['worst_depth_mm'] for k in keys] +
                                [out[k]['seg_worst_mm'] for k in keys])
    out['total_contact'] = sum(out[k]['contact'] for k in keys)
    out['PASS'] = out['total_pen'] == 0 and out['total_seg_pen'] == 0
    return out
