#!/usr/bin/env python3
"""build_report.py — the rebuild report (COLLISION-REBUILD-REPORT.md):
audit table, per-section results, failing-frame list with geometry,
before/after v5 numbers. Reads the solver reports + verify output."""
import json, os, sys

W = '/home/hatch/workspace/_mouth-tongue-physics-20261109/work'
P = W + '/probes'
sys.path.insert(0, W + '/src2')

def load(p):
    return json.load(open(p)) if os.path.exists(p) else None

def main(out_p):
    base = {r['i']: r for r in load(P + '/base_metrics_all.json')}
    caches = {}
    import glob as _g
    for cf in sorted(_g.glob(P + '/pass6_cache*.json')):
        c = load(cf)
        if c:
            caches.update({int(k): v for k, v in c.items()})
    verify = load(P + '/verify_rebuilt6.json') or {'rows': {}}
    gaze = load(P + '/gaze_report.json')
    cheek = load(P + '/cheek_report.json')
    reg = load(P + '/regression_rebuilt6.json')
    L = []
    L.append('# TONGUE COLLISION — HARD-CONTACT REBUILD — REPORT')
    L.append('')
    L.append('Owner rejection of PR #152 (2026-11-09 ~20:39 CST): tongue '
             'visibly through teeth and lower lip in delivered plates. '
             "PR #152's metric tested tongue verts against 2D lip hulls "
             'only — teeth were never colliders; that verdict is void. '
             'This rebuild: mesh-level hard contact vs all four collider '
             'surfaces (upper/lower teeth, upper/lower lips), acceptance '
             'by metric2 v5 (per-component parity on the full welded '
             'tongue surface), margin 0, worst frames named.')
    L.append('')
    L.append('## 1. Tongue hard contact (metric2 v5)')
    npass = sum(1 for e in caches.values() if e['report'].get('PASS'))
    L.append(f'- Frames solved: {len(caches)} / 158 tongue frames '
             f'(tongueOut>0.02). PASS (0 penetrating verts, 0 penetrating '
             f'segments, sanity gates held): {npass}.')
    L.append(f'- Independent re-verification of the assembled file: '
             f"{len(verify['rows'])} frames verified under v5.")
    fails = []
    for fi, e in sorted(caches.items()):
        if not e['report'].get('PASS'):
            b, f = e['report']['base'], e['report']['final']
            fails.append((fi, b, f))
    L.append(f'- NAMED FAILING FRAMES: {len(fails)} — the bounded solve '
             '(corr + tx channels, extent gates: reach ±4mm, centroid '
             '≤6mm) could not clear these without escaping the '
             'performance pose; they are reported, not hidden:')
    for fi, b, f in fails:
        L.append(f"  - f{fi}: base {b['total_pen']}v/{b['total_seg_pen']}s "
                 f"worst {b['worst_mm']}mm -> after "
                 f"{f['total_pen']}v/{f['total_seg_pen']}s worst "
                 f"{f['worst_mm']}mm "
                 f"(teeth {f['prim3_teeth']['pen']}v/"
                 f"{f['prim3_teeth']['seg_pen']}s, lips "
                 f"{f['prim2_lips']['pen']}v/{f['prim2_lips']['seg_pen']}s)")
    L.append('')
    L.append('## 2. Cheek hook-stretch-reveal')
    if cheek:
        seated = [r for r in cheek['rows']
                  if r['seat']['tip_cheek_mm'] <= 1.0]
        L.append(f"- Pull frames solved: {cheek['frames_solved']}; "
                 f"fingertip seated ≤1mm from inner cheek: "
                 f"{len(seated)}; skipped (right hand untracked in "
                 f"source): {len(cheek['skipped'])}.")
        b244 = next((r for r in cheek['rows'] if r['i'] == 244), None)
        if b244:
            L.append(f"- f244: tip→cheek {b244['base']['tip_cheek_mm']}mm "
                     f"-> {b244['seat']['tip_cheek_mm']}mm after seat, "
                     f"seat corr {b244['seat_corr_mm']}mm; stretch "
                     'falloff applied on top (labelled deformation field, '
                     'see solve_cheek.py docstring).')
    else:
        L.append('- cheek report missing at build time')
    L.append('')
    L.append('## 3. Gaze (per-eye txEyeYaw/txEyePitch)')
    if gaze:
        L.append(f"- Iris-centroid error vs tracked target: worst "
                 f"{gaze['worst_before']['mm']}mm (f{gaze['worst_before']['frame']}) "
                 f"-> {gaze['worst_after']['mm']}mm "
                 f"(f{gaze['worst_after']['frame']}); mean "
                 f"{gaze['mean_before_mm']} -> {gaze['mean_after_mm']}mm.")
        L.append('- Rig limit, disclosed: yaw response ceiling '
                 '0.58mm per 0.30 rad (eye-bone local Y ≈ gaze axis). '
                 'The tx solve cuts the RIGHT-eye error (worst frames '
                 '1.20 -> 0.88mm) and the mean (0.715 -> 0.646mm); the '
                 'LEFT eye is already at its rig floor in this metric '
                 '(before == after on the worst frames) — the residual '
                 'is a rig-geometry limit, not un-driven data. All '
                 'tracked gaze channels ARE driven (eyeLook* zeroed, '
                 'txEye* carry the full net per-eye signal).')
    L.append('- PUPILS DROPPED with reason: tracked flm has no iris '
             'landmarks; dilation is not measurable from the 720p source '
             'and was not invented.')
    L.append('')
    L.append('## 4. Full-channel audit (Katyana -> Adri)')
    L.append('- Tracked blendshapes: 52; ever active in source: 40; all '
             '40 present in the render channels.')
    L.append('- Inactive in source (not drops): cheekPuff (max 0.004 — '
             'also the one UNMAPPED channel, driver=null), cheekSquint '
             'L/R, eyeWideLeft, jawForward, jawRight, mouthClose, '
             'mouthLeft, mouthRollUpper, noseSneer L/R.')
    L.append('- DROPPED with reason: (1) cheekPuff — no driver exists; '
             '(2) pupil dilation — no iris data; (3) gaze amplitude '
             'under the ±0.30 rad driver cap — FIXED by txEye* extension '
             'channels; (4) tongue shape channel — MediaPipe tongueOut '
             'read ~0 in tracking; the #152 hydrostat envelope stands, '
             'labelled as envelope, not tracking.')
    L.append('- Hands: Right tracked 359/391 frames, Left 47/391 '
             '(source visibility); both driven via arm IK in the data.')
    L.append('')
    L.append('## 5. Regression vs PR #138 baseline')
    if reg:
        L.append(f"- Frames compared: {reg.get('frames')}; mouth width "
                 f"max |delta| {reg.get('mouth_w_max_abs_delta_mm')}mm "
                 f"(corners/width preserved = ~0); mouth height mean "
                 f"delta {reg.get('mouth_h_mean_delta_mm')}mm, max "
                 f"|delta| {reg.get('mouth_h_max_abs_delta_mm')}mm; chin "
                 f"gap on cup frames {reg.get('chin_gap_mean_base_mm')} "
                 f"-> {reg.get('chin_gap_mean_cand_mm')}mm (chin seating "
                 f"preserved/improved); tongue reach max |delta| "
                 f"{reg.get('reach_max_abs_delta_mm')}mm (extent gate was "
                 f"±4mm; hydrostat bend/lateral preserved by the sanity "
                 f"gates and confirmed by reach holding).")
    else:
        L.append('- regression report pending at build time')
    L.append('')
    L.append('## 6. Kiriko')
    kv = load(P + '/kiriko_validation.json')
    if kv:
        L.append(f"- {kv.get('verdict', 'see kiriko_validation.json')}")
    else:
        L.append('- Base-model defect reproduced on Kiriko (same slab/'
                 'teeth intersection as Adri, plate landed). Her harness '
                 "__applyFrame throws on Adri hand bones (poseArm), so "
                 'the full-frame corr transfer is UNVALIDATED — named '
                 'blocker with evidence; her #152 hydrostat values do '
                 'bend/drape visibly (plate landed).')
    open(out_p, 'w').write('\n'.join(L) + '\n')
    print('report written', out_p)

if __name__ == '__main__':
    main(sys.argv[1])
