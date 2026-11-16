#!/usr/bin/env python3
"""Merge viewer_gate.json + viewer_report.json into vNNN_gate_v2.json under 'viewer'.
Follows the video498 round4_v3 pattern: viewer worst median uses the same
>=10-jump floor as the gate; the raw worst (incl. tiny-sample joints) is named
in the note, never silently dropped."""
import hashlib, json, os, sys

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

for vid in ['130','153','366','052','085','011','141','150','132']:
    d = f'video{vid}'
    gate_p = os.path.join(d, f'v{vid}_gate_v2.json')
    vg = json.load(open(os.path.join('viewer_tmp', f'v{vid}_viewer', 'viewer_gate.json')))
    rep = json.load(open(os.path.join('viewer_tmp', f'v{vid}_viewer', 'viewer_report.json')))
    pj = rep['jumps']['per_joint']
    floored = sorted(((v['median'], k, v['n']) for k, v in pj.items() if v['n'] >= 10), reverse=True)
    raw = sorted(((v['median'], k, v['n']) for k, v in pj.items()), reverse=True)
    tele = sum(v.get('n_over_teleport', 0) for v in pj.values())
    bone_cv = max(((v['cv'], k) for k, v in rep['bones']['per_bone'].items()), default=(0.0, None))
    worst_med, worst_joint, worst_n = floored[0] if floored else (None, None, None)
    raw_med, raw_joint, raw_n = raw[0] if raw else (None, None, None)
    # finger-tip note: viewer counts pose finger tips in jumps; gate excludes them
    ft = {k: v for k, v in pj.items() if k in
          ('l_pinky','r_pinky','l_index','r_index','l_thumb','r_thumb')}
    ft_worst = sorted(((v['median'], k, v['n']) for k, v in ft.items()), reverse=True)[:1]
    note = (f"viewer ran the FULL overlay continuously "
            f"({rep['frames_decoded_continuously']}/{rep['info']['frames']} frames, "
            f"{rep['info']['fps']} fps, --bone-list current). "
            f"Worst median uses the gate's >=10-jump floor: {worst_med:.1f} {worst_joint} "
            f"(n={worst_n})" if worst_med is not None else "no joint with >=10 jumps")
    if raw and (raw_joint != worst_joint or raw_n < 10):
        note += (f"; raw worst median {raw_med:.1f} {raw_joint} (n={raw_n}) is a "
                 f"tiny-sample median the gate does not decide on.")
    if ft_worst:
        note += (f" Pose finger tips measured, never gated: worst {ft_worst[0][0]:.1f} "
                 f"{ft_worst[0][1]} (n={ft_worst[0][2]}).")
    note += (f" Chest line decided by CSV ({vg['viewer_chest_line_csv_frames']} frames); "
             f"pixel Hough count {vg['viewer_chest_line_frames']} is corroboration only "
             f"(unreliable on mp4v). Face zigzag likewise by CSV "
             f"({vg['viewer_face_zigzag_csv_frames']} frames).")
    viewer = dict(vg)
    viewer['viewer_worst_median'] = worst_med
    viewer['viewer_worst_median_joint'] = worst_joint
    viewer['viewer_teleports'] = tele
    viewer['viewer_bone_cv_max'] = bone_cv[0]
    viewer['viewer_bone_cv_max_bone'] = bone_cv[1]
    viewer['note'] = note
    viewer['overlay_sha256'] = sha256(os.path.join(d, f'v{vid}_overlay_v2.mp4'))
    g = json.load(open(gate_p))
    g['viewer'] = viewer
    json.dump(g, open(gate_p, 'w'), indent=1)
    print(f"v{vid}: merged viewer {vg['viewer_verdict']} "
          f"(worst_med {worst_med:.1f} {worst_joint} n={worst_n}; tele {tele}; "
          f"bone_cv {bone_cv[0]:.3f} {bone_cv[1]}; chest_csv {vg['viewer_chest_line_csv_frames']}; "
          f"zig_csv {vg['viewer_face_zigzag_csv_frames']})")
