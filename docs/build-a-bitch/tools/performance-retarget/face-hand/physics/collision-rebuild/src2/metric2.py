#!/usr/bin/env python3
"""metric2 — v5 acceptance metric: PER-COMPONENT parity + exact edge spans.

Why v5: prim3 (teeth) is 32 separate OPEN shells and prim2 (lips) is one
open sheet (68 boundary edges). Whole-mesh majority parity on such geometry
is meaningless — proven: 528 of prim3's own verts read "inside" prim3,
because axis rays cross both tooth rows and the mouth gap between them
counts as enclosed. Per-component parity restores a true solid test: each
tooth is its own component; a point inside any single tooth is genuinely
inside that tooth. For prim2 (single open sheet), the solid is built by
closing the sheet with a back wall offset along the negative average
vert-normal direction (interior side), turning the lip band into a thin
closed solid; parity vs that solid is the lip test.

PASS = 0 penetrating tongue verts AND 0 penetrating tongue edge spans,
vs teeth components + closed lip solid. Depths = distance to the collider
surface for penetrating samples.
"""
import numpy as np
import surf

def components(F):
    """Face-index lists per connected component (welded index space)."""
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for a, b, c in F:
        for x, y in ((int(a), int(b)), (int(b), int(c))):
            ra, rb = find(x), find(y)
            if ra != rb: parent[ra] = rb
    from collections import defaultdict
    out = defaultdict(list)
    for fi, f in enumerate(F):
        out[find(int(f[0]))].append(fi)
    return [F[np.array(v)] for v in out.values()]

def vert_normals(P, F):
    fn = surf.face_normals(P, F)
    vn = np.zeros_like(P)
    np.add.at(vn, F[:, 0], fn); np.add.at(vn, F[:, 1], fn); np.add.at(vn, F[:, 2], fn)
    ln = np.linalg.norm(vn, axis=1, keepdims=True); ln[ln == 0] = 1
    return vn / ln

def close_sheet(P, F, depth=0.004):
    """Close an open sheet: offset copy along -vertNormals (interior side),
    stitch boundary loops with side walls, flip the back copy's winding.
    Interior side determination: callers pass depth>0; orientation of the
    back wall is set by reversed winding so the solid is consistent.
    Returns (V2, F2). NOTE: normals direction sign is chosen so the offset
    goes AWAY from the average vert normal; if the sheet's normals point
    into the mouth, -vn is outward-to-lips... The caller must verify with
    known points (see metric2_selftest in pass4)."""
    vn = vert_normals(P, F)
    back = P - vn * depth
    V2 = np.concatenate([P, back])
    Fb = F[:, [0, 2, 1]] + len(P)
    # boundary edges (appear once)
    from collections import Counter
    ec = Counter()
    for a, b, c in F:
        for x, y in ((int(a), int(b)), (int(b), int(c)), (int(c), int(a))):
            ec[(min(x, y), max(x, y))] += 1
    walls = []
    for (x, y), n in ec.items():
        if n == 1:
            walls.append([x, y, y + len(P)])
            walls.append([x, y + len(P), x + len(P)])
    F2 = np.concatenate([F, Fb, np.array(walls, dtype=int).reshape(-1, 3)])
    return V2, F2

def inside_any(P, comp_faces, Q):
    """Per-component parity: inside ANY component."""
    tot = np.zeros(len(Q), dtype=bool)
    for Fc in comp_faces:
        tot |= surf.point_parity_grid(P, Fc, Q)
    return tot

def edge_spans_inside(P, comp_faces_or_solid, T, E, samples_per_span=5):
    """For each tongue edge, find interior spans via exact crossings against
    the FULL face set (crossings are surface events, valid on open meshes),
    then classify span midpoints per component."""
    F = comp_faces_or_solid if isinstance(comp_faces_or_solid, np.ndarray) else None
    raise NotImplementedError('use frame_metric2')

def frame_metric2(T, TF, prim_pos, F3, F2, lip_depth=0.004):
    """T: tongue (136,3) posed. prim_pos: {2: posed prim2, 3: posed prim3}
    in WELDED vertex space must match F2/F3 — callers pass posed welded
    positions (built by averaging dup rows) OR raw rows when F was welded
    from the same raw layout. Here F3/F2 are welded from BIND positions;
    prim_pos must be welded-space posed positions."""
    out = {}
    tot_v = 0; tot_s = 0; worst = 0.0; contact = 0
    E = None
    from metric_full import edges_of
    E = edges_of(TF)
    P0 = T[E[:, 0]]; P1 = T[E[:, 1]]
    # ---- teeth: per-component
    P3 = prim_pos[3]
    comps3 = components(F3)
    inside = inside_any(P3, comps3, T)
    d3, cp3, fi3 = surf.tri_closest(P3, F3, T)
    pen = int(inside.sum())
    dep = np.where(inside, d3, 0.0)
    spen, sworst = _span_count(P3, comps3, None, P0, P1, T)
    out['prim3_teeth'] = dict(pen=pen, seg_pen=spen, worst_mm=round(float(dep.max()) * 1000, 2) if pen else round(sworst * 1000, 2))
    tot_v += pen; tot_s += spen; worst = max(worst, float(dep.max()) * 1000 if pen else 0.0, sworst * 1000)
    contact += int(((~inside) & (d3 <= 0.0005)).sum())
    # ---- lips: closed solid
    P2 = prim_pos[2]
    V2c, F2c = close_sheet(P2, F2, lip_depth)
    inside2 = surf.point_parity_grid(V2c, F2c, T)
    d2, cp2, fi2 = surf.tri_closest(P2, F2, T)
    pen2 = int(inside2.sum())
    dep2 = np.where(inside2, d2, 0.0)
    spen2, sworst2 = _span_count(V2c, None, F2c, P0, P1, T)
    out['prim2_lips'] = dict(pen=pen2, seg_pen=spen2, worst_mm=round(float(dep2.max()) * 1000, 2) if pen2 else round(sworst2 * 1000, 2))
    tot_v += pen2; tot_s += spen2; worst = max(worst, float(dep2.max()) * 1000 if pen2 else 0.0, sworst2 * 1000)
    contact += int(((~inside2) & (d2 <= 0.0005)).sum())
    out.update(total_pen=tot_v, total_seg_pen=tot_s, worst_mm=round(worst, 2),
               contact=contact, PASS=(tot_v == 0 and tot_s == 0))
    return out

def _span_count(P, comps, solid_F, P0, P1, T):
    """Count tongue edges with an interior span. Crossings computed against
    the full face set; span midpoints classified per-component (teeth) or
    against the closed solid (lips)."""
    if comps is not None:
        Fall = np.concatenate(comps)
    else:
        Fall = solid_F
    cross = surf.segment_mesh_crossings(P0, P1, P, Fall)
    spen = 0; worst = 0.0
    for ei, ts in enumerate(cross):
        if len(ts) == 0: continue
        bounds = np.concatenate([[0.0], ts, [1.0]])
        for si in range(len(bounds) - 1):
            tm_ = 0.5 * (bounds[si] + bounds[si + 1])
            if tm_ <= 0 or tm_ >= 1: continue
            mid = P0[ei] + tm_ * (P1[ei] - P0[ei])
            if comps is not None:
                ins = inside_any(P, comps, mid[None])[0]
            else:
                ins = surf.point_parity_grid(P, Fall, mid[None])[0]
            if ins:
                ss = np.linspace(bounds[si], bounds[si + 1], 5)
                pts = P0[ei][None] + ss[:, None] * (P1[ei] - P0[ei])[None]
                dd, _, _ = surf.tri_closest(P, Fall, pts)
                worst = max(worst, float(dd.max())); spen += 1
                break
    return spen, worst
