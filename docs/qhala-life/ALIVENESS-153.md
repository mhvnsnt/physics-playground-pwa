# Qhala real life clip — aliveness measurement (source: video 153, tracked mocap)

Work dir: `~/workspace/qhala-life-mocap/` (this job). Retarget blend (already built by the
Qhala lane, reused — NOT rebuilt): `~/workspace/models-do-top15/qhala-lane/v153_qhala.blend`
(144 MB, 1917/1917 frames keyed, IK-target driven on Qhala's own rig, face via verified
mapping `~/workspace/face-tongue-wiring/mappings/qhala.json`: 48 mapped / 4 candidate
(jawForward, jawLeft, jawRight, cheekPuff via shared mapped controls) / 0 unmapped).

## Source clip picked: video 153 — POSING + HIP SWAY

- Single woman (DreamThru Sinz), living room, standing dance/posing to camera, hip sway
  and weight shift in place, arm gestures, hand on hip, lip-sync faces.
- 1917 frames @ 30 fps (63.9 s), one continuous take, zero scene cuts.
- Coverage (re-counted from `detected` columns): pose 1905/1917, face 1324/1917,
  hands 1284/1917. No tongue column in any blendshape CSV — tongue stays still.
- Why 153: mandated first workhorse; long, full-body, posing + sway with a real
  lip-sync face track. 139 rejected for a LIFE clip (legs cut below thigh in source,
  knees 8%/4%, ankles 0% — upper-body only). 052 is reserve #2 (dance + turns).
- Render window picked: **source frames 1560–1799 (Blender frames 1561–1800), 240f = 8.0 s**,
  front + back. Picked by combined motion×face score (see below). The full 1917f × 2
  cameras at CPU Cycles pace is ~26+ hours — not feasible; the 8 s window is the honest
  deliverable, stated as a window, never as the full clip.

## Aliveness gate — measured from the tracked pose CSVs (NOT from a screenshot)

Video is 1440×2560; landmarks are normalized 0–1. Arm angle = at the shoulder, between
shoulder→hip (torso direction) and shoulder→elbow. 0° = arm hanging at side,
~90° = T-pose horizontal, ~180° = arm straight up.

| Body part | Measurement (full clip, 1905 detected frames) | Verdict |
|---|---|---|
| Arms | L median 57°, range 0–171°; R median 45°, range 0–179° | MOVING — full range, not held |
| Arms held T-pose? | Longest run BOTH arms >85°: 64f (2.13 s) at f1681–1744 — elbows ABOVE shoulders at mid-run (elbow_y 0.265 vs shoulder_y 0.404) = arms-RAISED dance move, not a horizontal T-pose hold | PASS — transient raise, resolves |
| Hips | Hip-center x range 0.33 of frame width (476 px), y range 0.41 (1058 px) | MOVING — big sway |
| Hips circling alone? | corr(hip-x, shoulder-x) = 0.71 (strong — hips move WITH shoulders); corr(hip-x, ankle-x) = 0.49 (feet participate); corr(hip-x, hip-y) = 0.24 (no circular trajectory) | PASS — coordinated weight shift, not isolated hip circling |
| Legs/feet | Knee-center x range 0.48 width (696 px); ankle x L range 0.61 (880 px), R 0.42 (610 px) | MOVING — feet step/shift with weight |
| Shoulders/torso | Shoulder-center x range 0.40 width (572 px) | MOVING with hips |

### Why the OLD clip failed this gate (for comparison)

`QHala_AUTHORED_LIFE_v01`: upper arms 88.8–105.4° at EVERY sampled time (held T-pose),
biggest motion a 54° spine twist mid-clip (hips circling while torso/breasts/legs stay
put), only 87/1463 channels change >1°. Full numbers:
`~/workspace/integrated-rebuild/proof/select-world-fix/FIX16-VIDEO.md`.

### Render window 1560–1799 (Blender 1561–1800)

- Motion score (hip + arm deltas): 2774 — best combined motion×face window in the clip.
- Face detected: 104/240 (face is held from last detection on the rest — turns away).
  The pucker window 780–1019 has face 202/240 but motion only 649 (mostly held pout) —
  body aliveness wins for this job; the face freeze on turn-away frames is stated, not hidden.
- In-window: arm L median 68° range 2–171°, R median 47° range 1–179°; hip-x range
  330 px, hip-y 346 px. Contains the f1681–1744 arms-raised passage (dance raise).
- Face peaks in window: checked at render time from the blendshape CSV (pucker max
  0.9967 @ f858 is OUTSIDE the window — the window's face is lip-sync/talking, not the
  big pout; stated, not claimed otherwise).

## Face mapping (Qhala, verified)

48 mapped / 4 candidate / 0 unmapped. Candidates (jawForward, jawLeft, jawRight,
cheekPuff) driven only through their shared mapped controls, named in the retarget run
(`v153_run.json`: candidate_channels_used). No tongue column in 153's CSVs — tongue
stays still. CheekPuff is a CANDIDATE (cheek_forward_master = forward-moving cheek
control, not a true puff) — never claimed as verified puff.

## Render plan

- Script: `render_seq_qhala.py` (lane, front camera, fixed framing: aims at body frontal
  plane y=0, margin 1.25) + `render_seq_qhala_back.py` (this job, camera flipped to +Y).
- 480×640 PNG, Cycles 32 samples, denoised, bright plain background (white world, sun +
  key/fill), resume by frame existence, chunks of 40.
- Phase A: wait for slot → 3 test stills (front, Blender f1561/1680/1800) → VIEW before GO.
- Phase B: front 1561–1800, then back 1561–1800, encode both @ 30 fps.
- Old arm-fix videos (`qhala-frontback-work/qhala_back_fixed.mp4`,
  `qhala_front_fixed.mp4`) are RELABELLED geometry-only arm-fix proof (see the
  correction note appended to that folder's REPORT.md) — never presented as alive.

## Status

- [x] Source picked (153), CSVs verified, aliveness measured — PASS on every gate above.
- [x] Lane's v153 re-test stills viewed 2026-11-05 ~14:20 (frame_0858, frame_1400 in
  `~/workspace/models-do-top15/qhala-lane/v153_frames/`): FRAMING FIX CONFIRMED — full body
  head to toes, feet in frame, headroom OK (was cropped at ankles before the margin 1.25 /
  aim-at-y=0 fix). Poses read as natural dance/posing, arms NOT held in T-pose (f858 one arm
  out in a gesture, f1400 arms down at hip level, one knee bent, weight on one leg).
  These are the lane's stills, not this job's — this job still renders its own window test
  stills (1561/1680/1800) before GO. Same camera code is reused, so framing is expected
  to hold.
- [ ] Blender slot (waiting — v151 driver rendering, Adri deform runner also queued).
- [x] 2026-11-05 ~13:03 VM RESTARTED (uptime 1 min at 13:04): first wait driver (12:06–13:03,
  12 checks) and the Adri deform wait_runner both died; v151 driver also died and was
  restarted by its coordinator (new PIDs, re-rendering gap chunks 65–80). Driver relaunched
  13:06 with a 2h deadline (total waited ≈ 57 min + 2h ≈ 3h, per the task cap). No lock was
  held at restart (never claimed). Lock handling fixed: `~/workspace/BLENDER-LOCK` is a
  DIRECTORY (created 09:52 by the v151 job) — the driver now claims it with mkdir and
  treats an owner-less dir as stale (only after a FREE check), instead of the old
  file-redirect claim that would have failed silently on a directory.
- [x] SLOT WAIT ENDED 2026-11-05 15:01 — NO SLOT, driver exited LOCK-BLOCKED (see below).
  v151 finished 160/160 at ~14:13. The Qhala lane then claimed the lock at 14:32
  (`qhala-153-render` pid 30223) and started its FULL v153 render; at 15:02 Blender 43914
  (parent driver 30240) began frames 1–200 of 1917. The recorded lock PID 30223 is dead,
  but the job is alive under the new driver — the driver correctly refused to stomp it.
  The lane's full render covers this job's front window (frames 1561–1800) with the same
  blend, camera code and settings, so only the BACK view remains uniquely this job's.
  Re-queue: back render (240f, `render_seq_qhala_back.py`) + viewing + final report,
  after the lane's v153 render finishes or the parent sequences a gap. Do NOT run
  alongside the lane render. Adri deform fix is mid-flight (work3 saved 14:49, fix_v2a
  exit 0, no MEASURE3.json yet) and also still needs its measure/probe Blenders.
- [ ] Test stills viewed (framing: feet in frame? poses natural?).
- [ ] Front render 1561–1800.
- [ ] Back render 1561–1800.
- [ ] Videos encoded + frames viewed → final report.
