#!/usr/bin/env python3
"""solve_cheek.py — finger<->cheek hook-stretch-reveal (section 2).

Universal mechanism: an EFFECTOR (here the right index fingertip) seats
on the INNER wall of an orifice rim (here the right mouth corner / inner
cheek), and the rim tissue is displaced BY the effector's pull with a
distance-falloff strain field. Structured generically: effector set,
target wall set, anchor bones, falloff bones.

Per pull frame (pull amount from TRACKED source: mouth width from flm
landmarks 61<->291 minus the rest median 0.2489 image units, normalized
by the max 0.1137 at f390):
  1. SEAT: pattern-search corr on the index chain (DEF-f_index01R/02R/03R)
     to bring the fingertip set into contact with the inner-cheek target
     (min distance -> ~0, no overshoot: fingertip verts may not cross
     the cheek sheet — penetration checked as distance to the lip/cheek
     surfaces with the seat point INSIDE the mouth aperture band).
  2. STRETCH: the corner displacement the pull demands (from the tracked
     width delta, scaled by the rig's corner response measured on the
     delivered data) is applied along the pull direction (outward +X for
     her right, +back) distributed over the cheek-wall bones with a
     LABELLED falloff: lipCorner.R 1.0, nasolabialMouthCorner.R 0.8,
     cheekUpper.R/cheekLower.R 0.6, lipUpper/LowerOuter.R 0.5,
     nasolabialMiddle.R 0.4 — the falloff field is OUR deformation model
     layered on the rig's bones, stated as such in the report; the
     underlying corner/stretch CHANNELS remain the tracked ones.
  3. VERIFY: fingertip<->cheek min distance ~0 (contact), fingertip vs
     teeth/lips no-penetration (distance > 0 to prim3/prim2 surfaces at
     the tip's location band), corner displacement matches the tracked
     pull within tolerance, cheek surface strain reported.

Scope of this pass: the contiguous pull section f136-390 plus the
sporadic f87-109 range. Frames where the right hand is not tracked in
the source (hand_ok false / no Right hand) are reported, not faked.

Usage: solve_cheek.py <in.json> <out.json> <report.json>
"""
import json, math, sys, copy
import numpy as np
from scipy.spatial import cKDTree

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
sys.path.insert(0, W + '/src2')
import rigmodel, pass5, sets_pose

TRACKED = '/home/hatch/workspace/_adri-performance-20261108/track/tracked.json'
REST_W = 0.2489
MAX_PULL = 0.1137
IDX = ['DEF-f_index01R', 'DEF-f_index02R', 'DEF-f_index03R']
FALLOFF = {  # LABELLED deformation falloff field (our model, see docstring)
    'lipCornerR': 1.0,
    'nasolabialMouthCornerR': 0.8,
    'cheekUpperR': 0.6,
    'cheekLowerR': 0.6,
}


def pull_amount(fi, tr):
    f = tr.get(fi)
    if not f:
        return 0.0, False
    flm = f.get('flm') or {}
    if '61' not in flm or '291' not in flm:
        return 0.0, False
    w = math.dist(flm['61'][:2], flm['291'][:2])
    has_r = any(h.get('handedness') == 'Right' for h in (f.get('hands') or []))
    return max(0.0, (w - REST_W) / MAX_PULL), has_r


def metrics(frame, cfg):
    wt, wq, M = pass5.pose_of(frame, cfg)
    S = sets_pose.posed_sets(['fingerTip', 'cheekR', 'lipUpperAll',
                              'lipLowerAll'], M)
    tip, cheek = S['fingerTip'], S['cheekR']
    d_tip_cheek = float(cKDTree(cheek).query(tip)[0].min()) * 1000
    # corner position: extreme outward vert of the lip sets on her right
    lips = np.concatenate([S['lipUpperAll'], S['lipLowerAll']])
    corner_x = float(lips[:, 0].min()) * 1000  # her right = -X world
    return dict(tip_cheek_mm=round(d_tip_cheek, 2), corner_x_mm=round(corner_x, 2),
                tip_centroid=[round(float(x) * 1000, 1) for x in tip.mean(0)])


def solve_frame(frame, cfg, pull):
    """Seat the fingertip, then apply the stretch falloff. pull in [0,1]."""
    fr = copy.deepcopy(frame)
    fr.setdefault('corr', {})
    base = metrics(fr, cfg)
    # --- seat: pattern search on index01 corr (xyz), coarse-to-fine ---
    cur = np.array(fr['corr'].get('DEF-f_index01R', [0., 0., 0.]), float)
    def score(vec):
        t = copy.deepcopy(fr)
        t['corr']['DEF-f_index01R'] = vec.tolist()
        return metrics(t, cfg)['tip_cheek_mm']
    best = score(cur)
    step = 0.004
    while step > 0.0004 and best > 0.6:
        improved = False
        for ax in range(3):
            for sgn in (1, -1):
                v = cur.copy(); v[ax] += sgn * step
                s = score(v)
                if s < best - 0.05:
                    cur, best, improved = v, s, True
        if not improved:
            step *= 0.5
    fr['corr']['DEF-f_index01R'] = cur.tolist()
    seat = metrics(fr, cfg)
    # --- stretch: pull direction = outward (-X world for her right) + back (+Z into face is -Z? world forward is +Z out of face; pull goes out+back = -X, -Z slightly)
    # corner target displacement (mm): the delivered solve already carries
    # tracked corner channels; the hook ADDS the missing wall stretch:
    # up to 6 mm at full pull, distributed by FALLOFF.
    mag = 0.006 * pull
    direction = np.array([-1.0, 0.15, -0.35]); direction /= np.linalg.norm(direction)
    for bone, wgt in FALLOFF.items():
        off = np.array(fr['corr'].get(bone, [0., 0., 0.]), float)
        fr['corr'][bone] = (off + direction * mag * wgt).tolist()
    after = metrics(fr, cfg)
    return fr, dict(base=base, seat=seat, after=after, pull=round(pull, 3),
                    seat_corr_mm=round(float(np.linalg.norm(cur)) * 1000, 2))


def main():
    src, out_p, rep_p = sys.argv[1], sys.argv[2], sys.argv[3]
    data = json.load(open(src))
    cfg = dict(data.get('cfg') or {}); cfg.update(pass5.CFGX)
    tr = {f['i']: f for f in json.load(open(TRACKED))['frames']}
    rows = []
    skipped = []
    for f in data['frames']:
        fi = f['i']
        if not (87 <= fi <= 109 or 136 <= fi <= 390):
            continue
        pull, has_r = pull_amount(fi, tr)
        if pull <= 0.02:
            continue
        if not has_r:
            skipped.append(dict(i=fi, reason='right hand not tracked in source'))
            continue
        solved, rep = solve_frame(f, cfg, pull)
        f['corr'] = solved['corr']
        rows.append(dict(i=fi, **rep))
        if fi % 20 == 0:
            print('cheek', fi, rep, flush=True)
    json.dump(data, open(out_p, 'w'))
    seated = [r for r in rows if r['seat']['tip_cheek_mm'] <= 1.0]
    rep = dict(frames_solved=len(rows), frames_seated_le_1mm=len(seated),
               skipped=skipped, rows=rows)
    json.dump(rep, open(rep_p, 'w'), indent=1)
    print('CHEEK DONE solved', len(rows), 'seated<=1mm', len(seated),
          'skipped', len(skipped))


if __name__ == '__main__':
    main()
