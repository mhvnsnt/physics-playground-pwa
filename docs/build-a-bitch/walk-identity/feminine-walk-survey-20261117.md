# FEMININE WALK SURVEY — LAFAN1 Walk Takes, Measured (Stream C, 2026-11-17)

Owner brief (2026-11-17 ~06:13 EST): better, MORE NATURAL FEMININE WALKS.
Current walks "don't look very human, they look like they are walking for the
first time." Individual walks per model are SECONDARY — first every walk must
read as a real woman walking naturally. This survey ranks REAL mocap walk
takes by MEASURED gait markers. LAFAN1 states NO gender for its 5 subjects —
ranking is by measured feminine-gait markers, never by actor sex.

## Source + licence

- Source: LAFAN1 (Ubisoft La Forge Animation Dataset), `lafan1.zip` 137 MB,
  direct from Ubisoft GitHub. 77 sequences, 5 subjects, 4 Walk-theme takes
  (`walk1`/`walk2`/`walk3`/`walk4`, "different styles"), 12 subject-takes
  measured here. Licence: **CC BY-NC-ND 4.0 — internal/proof only** unless
  the owner decides otherwise. Do NOT ship these clips commercially.
- Broken v1 LAFAN1 clips still sit in `content/animations/lafan1/` on main —
  DO NOT USE; flagged for removal (not removed by this lane).
- Mixamo feminine walks (Female Walk, Feminine Walk Forward, Catwalk Walk,
  Female Tough Walk, Female Stop And Start Walking): BROWSER-GATED — need a
  browser lane + Adobe sign-in to download. See `BROWSER-QUEUE.md` in the
  Stream C workdir. Ranking proceeds on LAFAN1 and does NOT wait on Mixamo.

## Method (gait_measure.py v3, workdir + this repo)

BVH parse + FK, auto-picked steadiest straight walking window (180f preferred,
120f then 90f fallback), window-LOCAL forward axis, pelvis yaw/roll from the
hip-line JOINT POSITIONS (rotation matrices tumble on turns), yaw-PTP heading
gate, head-height gate relative to file median (takes contain bends/falls),
strike step-time sanity 0.3–1.0 s. Two earlier picker versions produced
untrustworthy numbers (idle windows, turn windows, sway 1–3 m) and were
discarded — v1/v2 JSONs are superseded, v4 is the record.
`walk_valid` = "is a real walk" (cadence 70–170, stride 0.5–1.6 m,
speed 0.7–1.5 m/s, bob < 0.12 m, knee 40–75°, clearance 0.05–0.25 m,
≥6 strikes, yaw < 20°, roll < 20°). The feminine-natural score (0–12.5) is a
separate weighted composite of feminine-gait markers: sway/stride, pelvis
roll, cadence ~115–135, step width 0.10–0.20 m, elbow range, arm swing 12–25°,
low jerk, stride 0.6–0.9 m, speed 0.8–1.2 m/s, clearance, bob.

## Baseline — the approved walk to beat

`walk1` is the approved Kiriko base walk (PR #195). Its only valid take is
**walk1_subject1** [6060,6240] 180f: speed 1.00 m/s, cadence 85.7, stride
1.371 m, step width 0.136 m, sway 0.112 m, roll 18.3°, yaw 12.2°, bob 0.082 m,
hip 11.7°, knee 68.4°, arm 12.5°, elbow 25.0°, clearance 0.182 m,
jerk 41.9 m/s³. Slow cadence, long stride, roughest jerk of the valid set —
this is the "first-time walker" stiffness to beat. (A walk1 median across all
3 subjects is contaminated by two turn-windows; walk1_subject1 alone is the
honest baseline.)

## Ranked candidates (6/12 walk_valid)

| # | Take | Score | Window | Speed | Cad | Stride | Sway | Sway/stride | Roll | Arm | Elbow | Width | Jerk |
|---|------|-------|--------|-------|-----|--------|------|-------------|------|-----|-------|-------|------|
| 1 | walk3_subject2 | 11.47 | [3180,3360] 180f | 0.827 | 156.5 | 0.749 | 0.237 | 0.32 | 11.4 | 19.9 | 73.6 | 0.214 | 28.2 |
| 2 | walk4_subject1 | 9.68 | [1200,1380] 180f | 0.742 | 156.5 | 0.540 | 0.252 | 0.47 | 10.8 | 7.3 | 5.8 | 0.137 | 34.2 |
| 3 | walk3_subject1 | 8.61 | [6690,6810] 120f | 0.735 | 105.9 | 0.992 | 0.048 | 0.05 | 9.5 | 10.9 | 18.9 | 0.178 | 25.9 |
| 4 | walk3_subject4 | 8.37 | [330,510] 180f | 1.039 | 94.7 | 1.328 | 0.144 | 0.11 | 10.3 | 10.4 | 20.2 | 0.190 | 29.1 |
| 5 | walk1_subject1 | 7.71 | [6060,6240] 180f | 1.000 | 85.7 | 1.371 | 0.112 | 0.08 | 18.3 | 12.5 | 25.0 | 0.136 | 41.9 |
| 6 | walk2_subject4 | 7.36 | [2730,2910] 180f | 0.703 | 72.0 | 1.221 | 0.058 | 0.05 | 10.6 | 9.5 | 11.0 | 0.135 | 19.0 |

**#1 walk3_subject2** — clear winner on LEGS only: highest sway/stride
among full-arm walks, most bent-arm carriage (elbow 73.6°), brisk cadence,
smooth. BUT see the correction below — its full 180f window FAILS the
upper-body gate (right hand at face level for the first half). Only its
clean tail [3279,3360] (81f, 2.7 s) ships.
**#2 walk4_subject1** — highest sway/stride (0.47) and steadiest heading
(yaw 8.8°) BUT arms barely swing (7.3°) with straight elbows (5.8°) — and
the upper-body gate now confirms it: hands ride high/stiff through the
whole window (only 60/180 clean frames, longest clean run 35f). DEMOTED —
do NOT ship as a natural walk.
**#3 walk3_subject1** — smoothest (jerk 25.9) but stiff hips (sway 0.048).
Window IS upper-body clean (281f clean run covers it). SHIPS.
**#4 walk3_subject4** — fastest, longest stride; least feminine markers —
but its window is upper-body clean end to end (360/360) and its legs are
solid. SHIPS FIRST.
**#5 walk1_subject1** — the baseline itself. **#6 walk2_subject4** — smoothest
jerk (19.0) but a slow stroll (cadence 72), stiff hips. Window clean; backup.

## CORRECTION 2026-11-17 PM — upper-body gate + facing (revises the ranking above)

The legs-only score missed two things the renders exposed, both checked
directly against the BVH by FK (ground truth — no Blender, no GLB, no
retarget in the loop; scripts `check_upper_body.py`, `hand_clean_runs.py`):

**1. FACING.** LAFAN1 takes face different ways in the studio. Pelvis yaw
(circular mean over the ranked window): walk1 **+3°**, walk3_subject1
**−4.1°** (same facing as walk1), walk3_subject4 **+179.6°**, walk3_subject2
tail **−176.4°**, walk4_subject1 **+166.9°**. The first proof test rendered
walk3_subject2 with the walk1 camera and showed Kiriko's BACK — the walk
was fine, the camera was on the wrong side. Fix: rotate the armature 180°
at render time for opposite-facing takes (presentation only, the motion is
untouched). Head yaw relative to the pelvis is NORMAL in every take
(walk3s2 −30°..+12°, walk3s4 −15°..+9°, walk4s1 −10°..+9°) — the "twisted
head" in the test frames was a back-view misread, not a defect.

**2. HAND GATE.** Clean = BOTH hands ≥ 0.15 m below their shoulder for the
whole window (a swinging walk hand never rises to shoulder/face level).
Results over each ranked window (plus margins): walk1 180/180 clean;
walk3_subject4 360/360 clean (hands −0.33/−0.35 m median — textbook
relaxed swing); walk3_subject1 283/300 clean (longest run 281f, covers the
window); walk2_subject4 342/360 clean (run 286f, covers the window);
walk3_subject2 only 96/180 clean — right hand at/above shoulder level
(max +0.08 m) for the first ~99 frames, then drops into a clean swing;
longest clean run 81f at [99,180) = absolute [3279,3360]. walk4_subject1
only 60/180 clean, longest run 35f — arms held up and stiff throughout
(hands −0.14/−0.17 m median, max +0.10 m).

**REVISED SHIPPABLE RANKING (legs + upper body, full-window clean only):**
#1 walk3_subject4 [330,510] 180f — legs 8.37, upper 360/360 clean.
#2 walk3_subject1 [6690,6810] 120f — legs 8.61, window clean.
#3 walk3_subject2 CLEAN TAIL [3279,3360] 81f (2.7 s) — best legs 11.47,
upper clean on the tail only. Backup: walk2_subject4 (clean window, slow
stroll). Demoted: walk4_subject1 (stiff/raised arms — fails the waddle
acceptance check: arms must swing like a walk).

## Not ranked (6/12)

- walk1_subject2, walk1_subject5 — NO straight walking window at 180/120/90f
  (turns/idle only; fallback windows are turns, yaw 83–92°).
- walk2_subject1 — best window is a jump/kick (knee 111.5°, clearance 0.499 m,
  cadence 0). Not a walk.
- walk2_subject3 — high-stepping (clearance 0.341 m); otherwise clean.
- walk3_subject3 — slow meander (0.51 m/s), bouncy (bob 0.177 m), 4 strikes.
- walk3_subject5 — slow (0.51 m/s), stiff knees (31.6°).

## Retarget plan

Reuse W11/W5 pipeline: `retarget_noamp.py` (primary-only, AMP off),
`bvh_glb_adapter.py`, `cleanup_pipeline.py` (pop repair BEFORE filter, fused
contact-aware ankle filter), `jitter_metrics.py`. Proof: walk-only
side-by-side shooter (`shoot_walk_sbs.py`, harness functions copied verbatim
— Workbench TEXTURE, 1280×720 @ 24fps, framing + clean-frame gates; the
harness itself cannot run in this lane, it imports `corrective_toolkit`
from a W17 ceiling workdir path and needs TOOLS_BLEND/JSON/HANDS_GLB for
its knee/elbow/hand segments). Served models: Kiriko
`examples/kiriko/Kiriko.glb`, Megami `examples/megami/Megami.glb`.
Retarget order (revised): walk3_subject4 FIRST, walk3_subject1 SECOND,
walk3_subject2 clean tail THIRD (81f), onto Kiriko + served Megami; old
walk1 vs new side-by-side proof videos, textured, full figure, 720p/24fps,
3 s excerpts (middle of each clip, 72 frames/side — full 6 s clips are in
the repo as GLBs). Opposite-facing takes get a 180° armature turn at render
time so both sides face the camera. Anatomy direction gate on every
retarget (knee: shin folds backward, heel toward buttocks; elbow: forearm
folds forward toward chest) by STILLS, plus full-motion review of every
proof video (dense frame sequence first, stills second). Waddle acceptance
checks on every new walk: arms swinging like a walk, legs with real
heel-strike + swing-through, body walking forward.
Retarget measurements so far (all residual 0.000°, gait FFT identical,
worst bone-direction 0.01–0.02°): walk3s2→Kiriko/Megami,
walk4s1→Kiriko/Megami — kept on file with sha256s; the walk3s2 full window
and walk4s1 are NOT the proof walks (hand/arms gate, see correction above)
and the walk3s2 tail replaces the full window.

## Residuals / open

- Mixamo feminine walks still BROWSER-GATED (parent's browser lane).
- walk1_subject2/5 + walk2_subject1 have no usable straight walk window in
  this dataset cut — no retarget from them.
- walk2_subject3 (high-step) and walk3_subject5 (slow, stiff) are second-tier
  candidates if more styles are wanted later.
- Full numbers: `gait_all12_v4.json` + `rank_v4.json` (Stream C workdir).
