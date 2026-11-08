#!/usr/bin/env python3
"""Batch F: merge viewer_gate.json (+ report extras) into vNNN_gate_v2.json
under "viewer", following the T0 pattern (video497/498 gate JSONs) and the
shared /tmp/merge_viewer.py logic. Out-dirs are batchF_viewer_out/vNNN_viewer
(/tmp is full). Usage: python3 batchF_merge_viewer.py <n>  (e.g. 218)
"""
import hashlib, json, os, sys

n = sys.argv[1]
BASE = os.path.expanduser('~/workspace/video-mocap')
d = os.path.join(BASE, f'video{n}')
ov = os.path.join(d, f'v{n}_overlay_v2.mp4')
gate_p = os.path.join(d, f'v{n}_gate_v2.json')
vdir = os.path.join(BASE, 'batchF_viewer_out', f'v{n}_viewer')
vg = json.load(open(os.path.join(vdir, 'viewer_gate.json')))
rep = json.load(open(os.path.join(vdir, 'viewer_report.json')))

bones = rep.get('bones', {}).get('per_bone', {})
cv_max = max((b.get('cv', 0) for b in bones.values()), default=0)
jumps = rep.get('jumps', {}).get('per_joint', {})
tele = sum(j.get('n_over_teleport', 0) for j in jumps.values())
worst = max(jumps.items(), key=lambda kv: kv[1].get('median', 0)) if jumps else (None, {})
wmed, wjoint = (worst[1].get('median'), worst[0]) if worst[0] else (None, None)

sha = hashlib.sha256(open(ov, 'rb').read()).hexdigest()
frames = rep['info']['frames']
fps = rep['info']['fps']
decoded = vg['viewer_frames_decoded']
note = (f"viewer ran the FULL overlay continuously ({decoded}/{frames} frames, "
        f"{fps} fps, --bone-list current). "
        f"Chest line: pixel {vg['viewer_chest_line_frames']} frames, CSV {vg['viewer_chest_line_csv_frames']} frames "
        f"(CSV decides; pixel Hough is corroboration only, unreliable on mp4v). "
        f"Face zigzag: pixel {vg['viewer_face_zigzag_frames']} frames, CSV {vg['viewer_face_zigzag_csv_frames']} frames. "
        f"Bone cv max {cv_max:.3f} (limit 0.5). Teleports {tele}. "
        f"Worst median {wmed} ({wjoint}) over the viewer's per-joint medians.")
if vg['viewer_fail_reasons']:
    note += f" Viewer fail reasons: {vg['viewer_fail_reasons']}."

vg['viewer_bone_cv_max'] = cv_max
vg['viewer_teleports'] = tele
vg['viewer_worst_median'] = wmed
vg['viewer_worst_median_joint'] = wjoint
vg['note'] = note
vg['overlay_sha256'] = sha

g = json.load(open(gate_p))
g['viewer'] = vg
json.dump(g, open(gate_p, 'w'), indent=1)
print(f"v{n}: merged viewer {vg['viewer_verdict']} into {gate_p}")
print(f"  chest px={vg['viewer_chest_line_frames']} csv={vg['viewer_chest_line_csv_frames']} "
      f"zigzag px={vg['viewer_face_zigzag_frames']} csv={vg['viewer_face_zigzag_csv_frames']} "
      f"flicker_total={vg['viewer_flicker_total_toggles']} decoded={decoded}/{frames} "
      f"cv_max={cv_max:.3f} tele={tele} worst_med={wmed} ({wjoint})")
