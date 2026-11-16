import json, os, subprocess, sys
WORK = os.path.dirname(os.path.abspath(__file__))
n = sys.argv[1]
base = os.path.expanduser(f'~/workspace/video-mocap/video{n}')
content = json.load(open(os.path.join(WORK, 'content.json')))[n]
meta = {
 '006': dict(share='https://www.facebook.com/share/r/19cRHmRgeg/', reel='1590163615644842', owner='Daphaney Ramera', size=6271613, sha='768b7eb2f13ed10d193b537b0e1b19d26e2ec63778b349b9f8fea751345a64f3', codec='H.264', dims='720x1280', fps=30, dur=64.0),
 '007': dict(share='https://www.facebook.com/share/r/19mM1N9zJU/', reel='1264619046745775', owner='Calypsodreamsss', size=1563860, sha='af298b20759f10f1cc84d661fa2b3490947e505e8456862a5be6b2fca4bb9e16', codec='H.264', dims='720x1280', fps=30, dur=9.8),
 '008': dict(share='https://www.facebook.com/share/r/14vT9bsKy1i/', reel='1396628965729038', owner='Sasha Yogasha', size=3576254, sha='35fbabb1ae8db6c242655b89355e21a11c7d6fafb8500ec9310a15059bcf1f66', codec='H.264', dims='720x1280', fps=30, dur=26.218),
 '011': dict(share='https://www.facebook.com/share/r/18gvwTU3MU/', reel='1129657642937575', owner='Melissa Coleman', size=1457459, sha='687de31a7ae62e9a483abfd65063dd6bb9ccea73e66cc3b1ad7afa114a73826e', codec='H.264', dims='720x1280', fps=30, dur=9.285),
 '012': dict(share='https://www.facebook.com/share/v/19hfbEfmLL/', reel='2034997660513504', owner='Daphaney Ramera', size=14398645, sha='016484202f125ae4d4613ad027b0ff9bbb3e1e47461bd67ef7101bdae7aa00e8', codec='H.264', dims='720x1280', fps=30, dur=161.9),
 '013': dict(share='https://www.facebook.com/share/r/1A1pWrfqoM/', reel='1510582674212967', owner='Daphaney Ramera', size=7914767, sha='4248ab0f02db41d3a2e725bd7f4e6f9febffab40f2898f3123e80b63ee336ba7', codec='H.264', dims='720x1280', fps=30, dur=43.967),
 '016': dict(share='https://www.facebook.com/share/r/1M4fDqKGX6/', reel='1040538555493062', owner=None, size=10676892, sha='7b4863d4d7ef48bdd89e39d9f3029592be3351967586516f3723a7a1d0ebfd64', codec='H.264', dims='720x1280', fps=30, dur=71.909),
 '017': dict(share='https://www.facebook.com/share/r/18pz6pA87D/', reel='1782113012955625', owner=None, size=5279345, sha='9f1fa5d93aae7dfc5687b250175b9f1a9f660ff1a0430ee9d6ae61c2aeb', codec='H.264', dims='720x1280', fps=30, dur=57.967),
 '023': dict(share='https://www.facebook.com/share/r/1EECR6gXxE/', reel='1406876701350483', owner=None, size=1222843, sha='b4005c15b998d5ef1e7773a7cc698d7dab29f032c3402a17d349220907e0b3f5', codec='H.264', dims='720x1280', fps=24.063, dur=12.758),
 '026': dict(share='https://www.facebook.com/share/r/1B8cTft2Ee/', reel='1417578293571570', owner=None, size=5762613, sha='4cce5f60c8c822d962cf1a5d64fc97ffc5e2674e457f20a70a0aebfd84ed7bc3', codec='H.264', dims='576x1024', fps=30, dur=27.585),
 '027': dict(share='https://www.facebook.com/share/r/1D9z6qB5dH/', reel='1087746660515924', owner=None, size=2064778, sha='a01cfa3a43929679b80a97a9e08112323650a553dfd75860ea4227aca142505a', codec='H.264', dims='720x1280', fps=30, dur=9.2),
 '029': dict(share='https://www.facebook.com/share/r/1DfwBbEQtn/', reel=None, owner=None, size=1726300, sha='3352f5027515c491ed40cd6f1905afb3f5a692ff8dee0080eadf444fae537c6d', codec='H.264', dims='720x1280', fps=30, dur=8.846),
}[n]
st = json.loads(subprocess.run(['python3', os.path.join(WORK, 'stats.py'), base, n], capture_output=True, text=True).stdout)
num = int(n)
canon = f'https://www.facebook.com/reel/{meta["reel"]}' if meta['reel'] else 'not recorded in failed-list entry'
owner = meta['owner'] or 'unknown (not in failed-list record; not invented)'
frames = st['frames']
sil = {k: v for k, v in st['sil_px_medians'].items() if v is not None}
sil_s = json.dumps(sil) if sil else 'no silhouette row widths measurable (segmentation/landmark rows missing)'
notes = {
 'video': num, 'share_url': meta['share'], 'canonical_url': canon, 'owner': owner, 'caption': None,
 'bytes': meta['size'], 'sha256': meta['sha'], 'codec': meta['codec'], 'resolution': meta['dims'],
 'fps': meta['fps'], 'duration_s': meta['dur'], 'frames': frames,
 'tracks': {'pose': st['pose_det'], 'face_mesh': st['face_det'], 'blendshapes': st['blend_det'],
            'eyes_lips': st['eyes_det'], 'hands_frames': st['hand_frames'], 'body_params_rows': st['param_rows']},
 'body_params_pose_norm_median': st['pose_medians'],
 'silhouette_row_width_px_median': st['sil_px_medians'],
 'jiggle_proxies_detrend_sd': st['jiggle_proxies'],
 'segmentation_frames': st['seg_det'], 'upright_frames': st['upright_frames'], 'horizontal_frames': st['horizontal_frames'],
 'buttocks': content['buttocks'], 'blender_lessons': content['lessons'],
 'recovery': 'yt-dlp failed first (see RECOVERED.md); recovered 2026-11-04 via FDown browser public link box, no login, no private-video tool. No re-download by this job; source file verified by byte size before copying.',
}
json.dump(notes, open(os.path.join(base, f'video{n}_motion_notes.json'), 'w'), indent=1)
lessons_md = '\n'.join(f'- {l}' for l in content['lessons'])
report = f"""# Video {num} — full deeper mocap + study (RECOVERED via FDown browser download)

## Source
- Share link (verbatim): {meta['share']}
- Canonical reel: {canon}
- Owner/caption: {owner} / caption unknown (not in failed-list record; not invented)
- Route history: yt-dlp FAILED first (see RECOVERED.md for the original record). Recovered 2026-11-04 via the FDown browser route (FDown.vn public link box, highest MP4 quality offered, no login, no private-video tool, no FDown code copied). No re-download by this job — the file below was already on disk and its byte size was verified before copying.

## File (verified)
- v{n}.mp4 — {meta['size']} B, {meta['codec']}, {meta['dims']}, {meta['fps']} fps, {meta['dur']} s (ffprobe), {frames} frames (tracker rows).
- SHA-256: `{meta['sha']}`
- No H.264 working copy needed (source is already H.264, unlike the AV1 originals).
- Tracker: track{n}.py (MediaPipe Tasks API; video-mocap venv; `LD_LIBRARY_PATH=video-mocap/lib` for libEGL). Tracking ran on v{n}.mp4.
- Frame checks: `frames/check_1.jpg` … `frames/check_5.jpg`.

## Content (frame-checked)
{content['content']}

## Tracks (every frame at source fps)
- Pose, 33 landmarks: v{n}_pose.csv — **{st['pose_det']}/{frames}**
- Face mesh, 478 landmarks: v{n}_face_mesh.csv — **{st['face_det']}/{frames}**
- Face blendshapes, 52 categories: v{n}_face_blendshapes.csv — **{st['blend_det']}/{frames}**
- Eyes/lips derived table: v{n}_eyes_lips.csv — **{st['eyes_det']}/{frames}**
- Hands, 2x21: v{n}_hands.csv — **{st['hand_frames']}/{frames}** frames with at least one hand ({st['hand_total']} hand instances total)
- Silhouette + body parameters: v{n}_body_params.csv — **{st['param_rows']}** rows, segmentation on {st['seg_det']} frames

## Body parameters (honesty rules)
- Filter: {content['orientation']} Upright frames (hip below shoulders in image coords) {st['upright_frames']}/{st['pose_det']} pose-detected; the rest are horizontal/inverted/bent by that simple rule.
- Pose medians (normalised, NOT cm): {json.dumps(st['pose_medians'])}
- Silhouette row widths at landmark rows, pixels only (NOT anatomical widths — 2D projection spans): {sil_s}. Circumference-style figures in the CSV are pi x row width, pixels only, ESTIMATES FROM 2D SILHOUETTE, NOT tape, NOT cm.
- Jiggle PROXIES only (15-frame rolling-median detrend SD, normalised): {json.dumps(st['jiggle_proxies'])} — motion-dominated by pose changes; do NOT use as tissue jiggle. Tissue displacement NOT MEASURED.
- Buttocks: {content['buttocks']}
- Thigh gap: NOT reported as a frontal gap unless the clip is a frontal standing view with separated thigh intervals; see body_params CSV thigh_gap_px column (values present only where the mask row split into two intervals) — no gap figure is claimed in this report.

## Blender / gameplay lessons (only what is visible)
{lessons_md}

No retarget claimed (tracking CSVs are not playable clips). No cm measurements. No ARKit/Rokoko claims.
"""
open(os.path.join(base, 'REPORT.md'), 'w').write(report)
res = {'video': num, 'share_link': meta['share'], 'reel_id': meta['reel'], 'file_bytes': meta['size'],
 'sha256': meta['sha'], 'codec': meta['codec'], 'width': int(meta['dims'].split('x')[0]), 'height': int(meta['dims'].split('x')[1]),
 'fps': meta['fps'], 'duration_s': meta['dur'], 'frames': frames,
 'owner': owner, 'caption': None, 'content': content['content'],
 'tracks': notes['tracks'], 'body_parameter_medians': st['pose_medians'],
 'silhouette_px_medians': st['sil_px_medians'], 'honesty_notes': 'Normalised/pixel units only, NOT cm. Jiggle figures are motion-dominated detrend proxies, NOT tissue jiggle. No retarget, no ARKit/Rokoko.',
 'blender_gameplay_lesson': content['lessons'], 'buttocks': content['buttocks']}
os.makedirs(os.path.expanduser('~/workspace/fdown-batch-47/results'), exist_ok=True)
json.dump(res, open(os.path.expanduser(f'~/workspace/fdown-batch-47/results/v{n}.json'), 'w'), indent=1)
print(f'v{n} done: frames={frames} pose={st["pose_det"]} face={st["face_det"]} hands={st["hand_frames"]}')
