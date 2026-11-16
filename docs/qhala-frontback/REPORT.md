# Qhala full-part fix + front view then back view — REPORT

Private only, staged only, nothing pushed to live. Working copy only;
originals untouched (`qhala_complete` source in `~/workspace/qhala-complete-100/`
was copied, never edited).

## What was fixed (authored, not retargeted — Qhala's original has 0 actions)

Base motion kept from the existing Pass 2 authored loop
(`QHala_AUTHORED_LIFE_v03`, 144 frames @ 24 fps): hips, spine, head,
arm IK targets, tail, eyetarget, blink/smile/lips/eyebrow shape keys.
On top of it, this job keyed (keyframes at 1/37/73/109/144, loop-closed)
in `qhala_frontback.blend`:

- **Wrists:** `bip_hand_fk_l/r` — gentle twist + sway, opposite sides.
- **Fingers:** all 30 segments (`bip_thumb/index/middle/ring/pinky_0/1/2_l/r`)
  — gentle curl peaking mid-loop. Honest note: at the frame-73 front still
  the hands read as open/spread rather than a closed curl; the keys move
  the fingers across the loop, but the mid-loop pose is open-fingered,
  not a natural closed curl. Do not claim "natural curl" from the stills
  alone — the video is needed to judge finger motion.
- **Toes/feet:** `bip_toe_l/r` (toe flex) + `bip_foot_fk_l/r` (ankle roll).
- **Tongue chain:** `tongue03/07/11/14` wave on top of the existing
  `tongue00-master` key (Qhala's chain is tongue00–14; only these
  segments were newly keyed).
- **Jaw:** tiny open at mid-loop (0.045 rad max).
- **Eyes:** `eyetarget.l/r` individual drift on top of the existing
  eyetarget motion.
- **Face shape keys (qhala_head):** pucker moment (0.30 at frame 109),
  smile 0.25 at 73, lips part 0.15 at 73, eyebrow up 0.12 at 73.
- **Arms:** already out of T-pose in the base loop — both stills show
  arms hanging relaxed at the sides, slightly bent. No arm fix was
  needed beyond the existing IK-target motion.
- **Upper body:** spine/hips/head motion carried over from v03.

NOT fixed / not claimed:
- No retargeted mocap clip exists for Qhala (CSVs are not playable
  clips); all motion here is authored. Never claim otherwise.
- Individual lip-bone motion (lip_01–05 chains) was not keyed — lips
  move via shape keys only in this pass.
- Finger curl direction/strength is unverified in motion (see note
  above) — needs the video to judge.

## Proof — VERIFIED stills (Cycles, 32 samples, denoising ON, bright
## plain background, real textured model, 480x640)

- Front, frame 73: `test_front73.png` — full body facing camera,
  arms relaxed at sides, face visible (green eyes, slight grin),
  feet/toes visible. Render time 225.4 s.
- Back, frame 73: `test_back73.png` — true back view (camera at
  +Y, verified not mirrored), tail visible, back pattern, arms at
  sides. Render time 215.7 s. Back camera: `Qhala_Camera_Back`
  at (0, 3.1, 1.05), rotation (1.529, 0, pi).

## Videos — DONE 2026-11-05 (this job, Blender Sequence 2 job 1)

Diagnosis (why her arms sat out): measured frame 73, evaluated depsgraph —
`bip_hand_ik_l/r` targets were FROZEN across the loop at (+/-0.254, -0.148,
1.066): 0.15 m clear of the thigh line, 0.20 m in front of the shoulder
plane, hip height; elbow pole targets parked at (+/-0.460, +0.473, 1.204),
far lateral AND behind, so elbows bowed out-back; hand-bone tails pointed
straight sideways (+x) = flat horizontal hands. Mesh follows the IK chain
(ORG == IK exactly), so moving the IK targets + hand rotation was the lever.
Fix v2 (`fix_arms2.py`, `qhala_armfix.blend`, copy of `qhala_frontback.blend`,
original untouched): hands moved to (+/-0.200, -0.010, ~0.995) at the side
plane, poles to (+/-0.270, +0.170, 1.230), hand tails down / slightly out /
slightly forward; keys 1/37/73/109/144, loop-closed; finger curl keys
scaled 1.6x (210 fcurves). Verified numerically in `fix_arms2.log`
(hand=(+/-0.196..0.208, -0.022..-0.002, 0.985..1.000),
taildir=(+/-0.119, -0.099, -0.988), poles as targeted, frames 1/73/144).

Proof stills — VIEWED this job (Cycles 32, denoising, bright, textured,
480x640, frame 73, from `qhala_armfix.blend`):
- `armfix_front73.png` (115.2 s) — arms hang relaxed at the sides, elbows
  slightly bent, hands down beside the thighs, fingers long/tapered with a
  slight tip curl, NOT T-pose, NOT flat spread hands. Hand-crop viewed too.
- `armfix_back73.png` (133.7 s) — true back view, tail visible, back
  pattern visible, arms at sides, hands down beside thighs.
- Honest limit: the finger curl reads gentle/subtle in the stills — Qhala's
  fingers are long tapered digits by model design; the curl keys move
  across the loop (scaled 1.6x) and the video is the judge of the sway.
  "Soft finger curl" is not claimed from the stills alone.

Videos (rendered this job, one Blender at a time, slot checked before
every launch; sibling 143 renders interleaved, frames ~30–370 s each
under load, resume-by-frame via `render_seq.py`):
- BACK FIRST: `qhala_back_fixed.mp4` — 48 frames (frames 1–142 every 3rd),
  480x640 h264, 2.000 s @ 24 fps, 54 KB, ffprobe nb_read_frames=48.
  `back_frames/` holds all 48 PNGs; `back_seq.log` ends SEQ_DONE.
- FRONT: `qhala_front_fixed.mp4` — 48 frames, 480x640 h264, 2.000 s @
  24 fps, 59 KB, ffprobe nb_read_frames=48. `front_frames/` holds all
  48 PNGs; `front_seq2.log` ends SEQ_DONE.
- Both are SAMPLED loops: every 3rd frame of the 144-frame loop assembled
  at 24 fps, so each video is 2.0 s (3x faster than the 6 s source loop).
  Frame 144 itself is not in the set (step lands on 142; 144 = frame-1
  values, loop-closed). First ffmpeg attempt used `frame_%04d.png` and
  stopped after 1 frame (numbering gaps); re-encoded with glob pattern —
  the verified files above are the glob encodes.
- Nothing was pushed; no live files changed. Staged only.

## Videos — NOT FINISHED (blocked, stated plainly) [SUPERSEDED — see above]

Front video (every 3rd frame, 48 frames, Cycles 32) and back video
(same) did NOT render in this job:
- Attempt 1 failed on a script bug (`use_persistent_data` is on
  `scene.render`, not `scene.cycles`) — fixed in `render_seq.py`.
- Attempt 2 was silently killed mid-first-frame while the VM ran at
  load average ~32 (sibling Blender renders, video trackers, ffmpeg,
  Chromium all competing; only ~160 MB free RAM at the time).
  A single Cycles frame here measures ~215–225 s even uncontended,
  so 48 frames/view needs a quiet window or GPU.
- Stills are NOT presented as the videos. No video file is claimed.

Resume (quiet window, one Blender at a time):
```
blender -b -t 2 -noaudio --python render_seq.py -- qhala_frontback.blend Qhala_Camera front_frames 1 144 3
ffmpeg -framerate 24 -i front_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p qhala_front_fixed.mp4
blender -b -t 2 -noaudio --python render_seq.py -- qhala_frontback.blend Qhala_Camera_Back back_frames 1 144 3
ffmpeg -framerate 24 -i back_frames/frame_%04d.png -c:v libx264 -pix_fmt yuv420p qhala_back_fixed.mp4
```
Documented as sampled (every 3rd frame) when assembled at 24 fps.
Alternative route needing Jay's separate OK: run these renders on the
verified free Kaggle GPU (T4 x2) — a private blend upload to Kaggle
needs his explicit OK first and was NOT done here.

## Files

- Working blend: `qhala_frontback.blend` (copy of v03 + fix keys + back camera)
- Build script: `build_fix2.py` (the working build; `build_fix.py` timed
  out on per-frame depsgraph updates and was superseded)
- Sequence script: `render_seq.py`
- Stills: `test_front73.png`, `test_back73.png`

---

## CORRECTION 2026-11-05 — these videos are NOT alive proof (Jay's rejection)

Jay rejected `qhala_back_fixed.mp4` / `qhala_front_fixed.mp4` outright: the arm fix was
hand-keyed (not mocap), the whole body is not moving or alive, torso/breasts are stuck in
world space while the hips float in a circle and the legs do not move. He is right on all
counts. The base loop (`QHala_AUTHORED_LIFE_v03`) was measured as a T-pose clip whose
biggest motion is a 54° spine twist — that twist IS the hips circling while everything
else stays put (see `~/workspace/integrated-rebuild/proof/select-world-fix/FIX16-VIDEO.md`).

**Relabelled status: GEOMETRY-ONLY ARM-FIX PROOF.** These two videos prove only that the
hand-IK targets were moved to the sides (arms hang at the sides instead of T-pose) at
frame 73. They prove NOTHING about life, motion, aliveness, or natural movement. Do not
present them as a life clip, an idle, or a moving Qhala. The real life clip is being
built from tracked mocap (video 153 retarget) in `~/workspace/qhala-life-mocap/`.
