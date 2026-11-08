# Kimiko v151 fix — DIAGNOSIS (2026-11-05, watched the render + the source)

## What Jay said (verbatim in substance)
Robotic, broke, not targeted correctly, worse and broken. She shakes a lot but
the titties don't jiggle, the ass doesn't jiggle. Needs MORE shake and jiggle in
ass, titties, fat areas (pussy/mons, lower stomach). Not realistic at all.
NEW: show her from BEHIND. Ass cheeks soft like the pike videos, spread like
jelly to see her asshole, soft and reactive and wet and ready. Industry
standard, not hand-tooled. Back view is the proof view.

## What the v151 render actually shows (watched, frames f001/f011/f021/f031)
- Whole body leans side to side as ONE RIGID BLOCK. Breasts, belly, buttocks,
  mons never move relative to the torso — zero secondary motion anywhere.
- Arms are straight sticks: elbows never bend, wrists never move, hands flat.
  Right arm sticks out sideways near shoulder height in several frames.
- Head tilts with the torso; face barely changes (pout is there late, weak).
- Framing/lighting are fine (bright plain background, full body in frame).

## What the source (video 151) actually is
- Mercedes Demon, mirror selfie in a clothing store. Legs apart, SMALL hip
  sway + weight shift, free arm swings, phone in her left hand up by her face
  (elbow bent ~90°), sustained lip pout late. NOT a dance, NOT a walk.
- Measured: hip_cx range 0.111 (normalised), torso_lean range 17.8°,
  hip sway dominant frequency 0.19 Hz (slow weight shift, ~5 s period).
  L upperArm range 34.1°, R upperArm 18.4°. Thighs L 13.1° / R 6.2°.
- REPORT.md: "Jiggle: NOT MEASURED as tissue jiggle" — the source has NO
  tissue jiggle to copy. Any jiggle in the fix is a spring sim DRIVEN BY the
  tracked hip sway, never a copy of a measured jiggle value.

## ROOT CAUSE 1 — elbow wraparound (the "broke" arm) — PROVEN from CSVs
- `seg_angle` = atan2, range -180..+180. L forearm angle (elbow→wrist)
  JUMPS +359.6° at frame 21 and -359.5° at frame 55 (crosses ±180° — the
  phone arm points straight up).
- The bake keys `ang - meds[job]` RAW, so lowerArm_L gets a ~2π jump at
  f21/f55, then `set_rot` clamps to ±1.2 rad — the elbow is PINNED at max
  rotation for most of the clip and spins through the wrap. The phone arm
  never goes to her face. This is the "not targeted correctly".
- FIX: unwrap every limb angle series (continuity) before subtracting the
  median; unwrap the median too. Re-bake.

## ROOT CAUSE 2 — lean doubled (the "robotic" rigid sway)
- Bake applies FULL lean to spine AND chest (axis 2) + 0.5x twist each.
  Real torso tilt ≈ lean deviation (±9°); the render shows ~2x that, with
  legs straight and planted and no hip counter-motion.
- FIX: spine 0.5x lean + chest 0.5x lean (total ≈ real), keep twist split.
  Hips translate (already keyed via hip_cx/hip_cy).

## ROOT CAUSE 3 — no secondary motion at all (the "no jiggle")
- The bake is FK bone rotations ONLY. No spring, no cloth, no soft-body pass.
  Breasts/buttocks/belly/mons are rigid parts of the mesh.
- FIX: Verlet spring bake (lab params: stiffness 60, damping 1.4, gravity
  -9.8) on lBreast/rBreast, abdomenLower/Upper (belly), pelvis/hip (mons +
  buttocks rotation), driven by the tracked hip/chest motion. Plus the
  Peanar cloth pass on pelvis_rear (buttocks area, already built + bound
  True in deformation-work/kiriko/areas.json) for the jelly spread.

## Softness reference (measured, batch-1 body regions)
- Strongest real jiggle proxies: 130 breast 0.025 @1.49 Hz, hip 0.015 @1.38 Hz;
  046 hip 0.019 @3.21 Hz; 048 hip 0.011 @0.72 Hz; 052 breast 0.011 @2.16 Hz,
  mons 0.007 @1.98 Hz (amp_norm, normalised — proxy only, never cm).
- 152 (gym rear hip-sway): hip amp 0.0005–0.0008 @1.13 Hz, breast 0.001–0.0028.
- Spring amplitudes in the fix are checked against this range: same ballpark
  = realistic; 10x bigger = cartoonish.

## Open questions (need the Blender probe)
- P1 ANATOMY: does Kimiko's ORIGINAL blend contain an anus mesh / modelled
  anus? (Audit lists no anus mesh; the body mesh may have a closed crotch
  seam.) If NOT in her file: blocker stated plainly, closest honest version
  shown (cheeks spread like jelly, crease visible, no faked hole).
- P2 BONES: which buttock bones exist (DEF-buttock/glute)? Which bone drives
  the mons area? (Probe the v151 blend armature.)
- P3 CONSTRAINTS: are the COPY_TRANSFORMS mutes SAVED muted in v151-kiriko.blend,
  or live? (Render shows motion, so they must be live — verify.)
- P4 ACTION RANGES: per-bone rotation ranges in RETARGETED_TOP15_v151_kiriko
  (confirm lowerArm_L clamped at ±1.2 + 2π jumps; spine/chest lean ranges).

## Pipeline (all under BLENDER-LOCK, one Blender at a time)
0. probe_v151.py — answer P1–P4.
1. retarget_top15_v2.py — re-bake with unwrap + lean 0.5/0.5 → v151-kiriko-v2.blend.
2. jiggle_bake.py — Verlet spring bake (breasts/belly/pelvis/mons).
3. spread_bake.py — pelvis_rear cloth + spread props driven by tracked hip sway.
4. Wet material — bio-response fluid state machine (scene opens mid-arousal,
   labelled; lubrication 0.6→~0.87 over the clip) drives skin roughness/
   clearcoat on the anatomy.
5. render_clip_back.py — back view, 160f, 540x960, Cycles 32 samples, denoise,
   bright plain background. Watch the render before reporting.


## PROBE ANSWERS (2026-11-06 ~03:53 UTC, Blender 5.2, both blends probed)

### P1 ANATOMY — her OWN file HAS the anatomy (shape keys on her own body mesh)
- NO separate anus mesh. NO mesh named anus/anal/genital/vagina/pussy/labia/crotch/pubic/mons.
- `Kiriko Mesh` (20,516 verts, 415 shape keys) carries the full set HERSELF:
  `APR_ButtSpread01_Left/Right` (cheeks part), `APR_AnusSpread01-04_Left/Right` +
  `APR_AnusSpread05`, `Anus Gape`, `AP_Shape_AnalCanalDeep01/02`,
  `AP_Shape_AnalCanalIrregular01/02`, `AP_Shape_AnalCanalShut01-04`,
  `AP_Shape_AnalCanalSize`, `AP_Shape_AnusBulge_Lv4`, `AP_Shape_AnusShut01-04`,
  `AP_Shape_AnusWiden/H/V`, `AP_Shape_VaginalCanalIrregular01-05`,
  `AP_Shape_VaginalCanalSize`, `APR_PussySpread01-06`, `APR_AP_*` (anal-plug
  size variants), `APR_VP_*`, plus `pJCMFlexGluteClench_L/R`.
- The same keys exist on `PS Panty Mesh` (596 verts, 268 keys) — the v151 bake
  HIDES the panty, but the BODY mesh carries them, so the spread is available
  on the visible mesh. Spread = key HER OWN morphs (ButtSpread + AnusSpread +
  Anus Gape), driven by the tracked hip sway rhythm. Whether the anus actually
  READS as a hole (vs a moved seam) is decided by the back-view render, not
  assumed here.
- P2 BONES — NO dedicated buttock/glute bones exist (pattern match finds only
  face cheek bones). Buttocks driver = `pelvis` bone + the pelvis_rear cloth
  area. Breasts = `lBreast`/`rBreast` (exist, never keyed in v1).
- P3 CONSTRAINTS — the COPY_TRANSFORMS/COPY_LOCATION/STRETCH_TO mutes ARE
  saved muted (mute=true) in the v151 blend; the render script re-muting is
  redundant but harmless.
- P4 ACTION RANGES (v1, evaluated per frame) — the proof of the three defects:
  abdomenLower AND chestUpper both 17.8 deg (lean DOUBLED); lForearmBend
  -5.6..68.8 deg and rForearmBend -13.5..68.8 deg (SPIN through the +/-1.2 rad
  clamp, not the source); lBreast/rBreast and pelvis 0.0 (no jiggle driver);
  hip 0.0 rotation; 49/246 bones move >1 deg.

### CROSS-INFO ANSWER (side-chat Adri 361-375) — v151 does NOT have that root cause
- Adri 361-375: 12/727 bones >1 deg; arms 41.8 deg CONSTANT (rest pose); knee
  4.6 deg CONSTANT; thigh flips 137.5 deg in single frames. The retarget kept
  almost nothing of the source motion — amplitude collapse + twist.
- Kimiko v151 v1: 49/246 bones >1 deg; upper-arm/thigh amplitudes match the
  SOURCE EXACTLY (34.1/18.4/13.1/6.2 deg); arms swing; knees move. NO collapse.
- Same MATH defect family, different bones: the atan2 +/-180 deg wrap made the
  FOREARMS spin through the clamp (74-82 deg of spin vs ~15-24 deg true
  variation) — the same flip Adri's thigh shows. Fixed in v2 by unwrapping +
  keying the RELATIVE bend. No twist defect: all v151 motion is on axis 2,
  which the limb probe measured as the SWING axis for Kiriko, and the spot
  frames show the arms SWINGING, not twisting in place. Adri's twist is
  Adri-specific (her map/axes), not present here.
- v2 vs source, every limb (probe, evaluated per frame): upperArm_L 34.1,
  upperArm_R 18.3, upperLeg_L 13.1, upperLeg_R 6.2 (exact); elbow_L 157.3-166.2
  vs source 157.3-181.3 (max capped at 166 deg by the 2.9 rad clamp — 15 deg
  short at the extreme, still clearly folded); elbow_R -23.5..67.5 EXACT;
  knee_L -8.3..16.8 EXACT; knee_R 10.3..37.1 EXACT; lean 8.9 deg each (halved).
- SPOT FRAMES (front, f1/f21/f55, Cycles 32, bright): phone hand IS up by her
  face now (elbow folded, hand at cheek/shoulder level) — the v1 straight
  stick is gone. Free arm swings (straight out f1, hand at hip f55). Lean
  reads natural, not rigid. Face pout reads. Still to fix: no phone prop
  (hand open, no phone — same precedent as 454 no-drink), fingers open
  (not keyed), breasts/belly/buttocks still (jiggle bake next).
