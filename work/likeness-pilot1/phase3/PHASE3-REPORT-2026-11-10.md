# Phase 3 — Daldri as Amii (Amii Möon): BUILD + RENDER + GATE REPORT

**Date:** 2026-11-10 ~08:40–15:17 CST. **Agent:** 1732534c-fd52-4129-a2f6-ced483d4732e.
**Status: BUILT + RENDERED. §6.1 render gate FAILED (same transfer limit as Megami).
§6.2 feature gates PASS. §6.3 animation gate: jaw + blink PASS, smile WEAK.**

## Deliverables (all in `~/workspace/likeness-pilot1/phase3/`)

- Build: `daldri_likeness.blend` (116,813,289 B, saved 15:16) + `likeness_build_log.json`
- Renders (8, Cycles 64, denoise ON, bright plain background, floor): `renders/`
  - `daldri_likeness_front_hs.png` (410,440 B) — §6.1 gate render
  - `daldri_likeness_front_full.png` (319,366 B)
  - `daldri_likeness_34_full.png` (317,821 B)
  - `daldri_likeness_back_full.png` (326,328 B)
  - `daldri_likeness_front_clothed.png` (311,519 B) — Seamstress outfit on
  - `daldri_likeness_smile.png` (410,433 B)
  - `daldri_likeness_jaw.png` (411,172 B)
  - `daldri_likeness_blink.png` (410,507 B)
- Gate: `renders/likeness_gate.json` — **FAIL** (see below)
- Render log: `renders/likeness_render_log.json`
- All 8 renders registered in `~/workspace/delivery-queue/pending.json` (2026-11-10 15:17 UTC).

## Build results (measured)

- **Alignment:** fx=−1, scale 1.503, RMS 0.0140 m (matches pre-validation exactly).
  Anchors vs GLB: nose 0.0 mm, eyeL 0.8 mm, eyeR 0.8 mm, chin 0.0 mm.
- **Photo Face shape key:** 6,021 verts moved, max face displacement 3.274 cm.
  Regions (cm, mean/max): chin_jaw 1.00/3.27, lips 0.60/1.41, nose 0.63/0.91,
  brows 0.93/2.91, forehead 0.47/0.72, cheeks 1.04/3.10.
- **Piercings (3, gold, `Piercings` rig-prop toggle = 1):** lip stud her-left of
  centre (0.0077, −0.0732, 2.5511), left-nostril stud (0.0124, −0.1084, 2.5951),
  left-brow stud outer third (0.0724, −0.0622, 2.7059). 6 objects (3 studs + 3 posts).
- **Locs: 44** (longest 0.602 m, tips z 2.24–2.32 = collarbone), purple "Hair with
  red" material, centre part. Scalp cap 597 verts (dark roots). Old straight hair
  banked (10 meshes hidden, not deleted).
- Transfer-check diagnostic (non-corresponding points — see note): nose err 2.1 cm,
  chin err 7.3 cm. The check compares Daldri's deformed anchor VERTEX to the ICT
  fitted LANDMARK (different anatomical points); it is not a gate.

## §6.1 render gate — FAIL (honest numbers)

MediaPipe Face Landmarker on `front_hs` vs v2 identity landmarks (face width 0.237633):

| Metric | Result | Bar |
|---|---|---|
| mean | **5.339%** | ≤3% |
| median | 5.085% | — |
| max | **13.938%** | ≤6% |

Per-region mean/max: eyes 1.85/3.37 (PASS), nose 4.20/5.83, lips 7.37/9.82,
brows 7.35/10.08, face_other 5.20/13.46, **jaw_outline 8.42/13.94 (worst)**.
Worst landmarks: 152 (chin, 13.94%), 377 (13.94%), 175 (13.46%), 400 (13.37%),
396 (13.27%), 148 (13.05%) — all jaw outline / face boundary.

**Diagnosis (same as Pilot 2 Megami):** the ICT fit passed (mean 2.103%) but the
RENDER fails — the nearest-vertex transfer is the limiting factor. Daldri's jaw
is broader than the woman's; her jaw verts sample ICT boundary verts whose delta
cannot pull them inward enough. The eyes match well (1.85%) because the alignment
anchors are the eyes+nose. **Named fix: landmark-based TPS/RBF transfer** (a new
method, not a tweak) — same fix Pilot 2 needs. NOT attempted in this run; it is
the parent's call whether to build it or present this version to Jay as-is
(Jay accepted Megami as v2 despite the same gate fail).

## §6.2 feature gates — PASS

- Locs count 44 (photos ~40–60, ±20% gate) ✓
- Longest loc 0.602 m, tips at collarbone ✓
- Piercings: all 3 present ✓
- Glasses: none in render (no-glasses likeness; Eye Glass meshes untouched) ✓
- Visual checks owed: centre part visible ✓, locs purple with dark roots ✓,
  face reads as the woman at first glance — PARTIAL (see defects below).

## §6.3 animation gate

| Control | Result | Verdict |
|---|---|---|
| Smile ("M Smile M" via Bone.006["1. Smile"]) | lip lift L 0.8 mm / R 0.6 mm, symmetric, max vert move 8.2 mm | WORKS, WEAK — reads as a faint/subtle smile, not a grin |
| Jaw (jaw_master, X +0.15 rad) | lower lip drops 15.0 mm, max vert move 24.1 mm | PASS — mouth visibly open, teeth visible in the render |
| Blink (lid bones, X −0.50 rad) | lids drop 6.7 mm both sides, moved=True, max move 13.4 mm | PASS — clear visible blink |

## Visual verdict (all 8 renders viewed)

- **Face reads as Amii at first glance** — full lips, defined nose, strong brows,
  Photo Face is working. Eyes match the identity well (gate eyes 1.85%).
- **DEFECT — locs hang across the face:** front-top locs drape over the forehead
  and eyes in the head-and-shoulders shots (same class as Megami's hair-over-face).
  The face-front root exclusion only covers low levels; the top-level locs hang
  down across the face. Needs routing to the sides (or shorter front locs).
- **DEFECT — smile weak:** 0.8 mm lip lift reads as a faint smile only.
- **T-pose arms** in the full-body shots (Daldri's rest pose; acceptable for a
  first showcase per Jay's rule, but Jay may flag it).
- **Twin tails visible** in the back shot (large pink fan shapes down the back of
  the thighs) — keep/hide call still owed after Jay sees them move + this face.
- Clothed shot correct (Seamstress outfit on, textured). Floor rule satisfied
  (standing on the floor, body height 1.922 m). Textured only, bright background.
- Piercings: lip stud visible as a small gold dot below the lower lip in the
  closeup; nostril/brow studs too small to confirm at this resolution.

## Script fixes made in this run (all measured, all in the scripts)

`build_likeness.py`:
1. **Local-vs-world coords (the first failure):** the body object is rotated 90° on
   X + offset (0, 0.0277, 1.4349), so mesh-local z spans −0.53..0.53 and the nose
   mask was empty. Fix: `base` = world coords (`matrix_world @ v.co`) for all
   measurement/query logic; shape key uses local coords with the delta mapped
   back through `matrix_world.inverted().to_3x3()`. Scalp-cap selection also
   switched to world coords.
2. **Eye anchors (1.49 cm off):** vertex centroid is tessellation-dependent (blend
   Eye L.001 903 verts vs GLB eyeball part 559 verts, same bbox). Fix: eye
   anchors = mesh bounding-box centres — reproduces the GLB values to <1 mm.
3. **Chin anchor (picked the neck bottom, z=2.4009, x=0.2114):** the chin is the
   front-most midline vert of the jaw's underside plateau. Fix: front-most vert
   in z [2.47, 2.49] → (0, 0.0120, 2.4807), the GLB chin exactly.
4. **OBJ import (Blender 5.2 removed `import_scene.obj`):** switched to
   `wm.obj_import` (verified: raw vertex coords preserved, axis conversion sits
   on the object rotation — cleared to identity so the baked coords are true).
5. **Locs (24 built, expected 44):** the fixed-radius (0.17 m) target + 5 cm
   tolerance dropped 20 roots — Daldri's head is narrower than 0.17 m (nearest
   distances up to 0.105 m). Fix: direction-based root find (outermost head vert
   in the direction, within ±0.04 of the target height) → all 44 roots on surface.

`render_likeness.py`:
6. **Outfit check failed (Seamstress pieces stayed visible):** the garment
   hide_render drivers read the ANIMATED prop values; `view_layer.update()` alone
   does not re-evaluate them. Fix: `scene.frame_set(1)` after the keyframes
   (same trap as Pond 295 / the tail-motion toggle fix).
7. **Smile read 0.0000 m:** "M Smile M" has a driver on its value
   (`___Smile` ← `pose.bones["Bone.006"]["1. Smile"]`); setting the key directly
   is overwritten back to 0. Fix: drive the Bone.006 prop (+ keyframe + frame_set).
8. **Jaw read 0.0000 m chin drop (render showed the mouth open):** two causes —
   (a) re-finding the nearest vert after the move picks a different vert; (b) the
   chin-tip vertex is head-weighted (dz −0.0000) while the lower lip drops 15 mm.
   Fix: track the SAME vertex indices before/after; jaw metric = lower-lip drop.
9. **Blink lifted the lids (+3.5 mm):** +0.25 on X opens the eye. Fix: −0.50 on X
   → lids drop 6.7 mm (probe: −0.25 → −3.6, −0.50 → −7.0, −0.75 → −9.7 mm, linear).

## What is NOT done

- §6.1 gate FAILED — TPS/RBF transfer fix not built (parent's call).
- Locs-over-face defect not fixed (needs re-routing + re-render).
- Smile is weak by the file's own key (8.2 mm max) — a stronger smile would need
  bone-driven lip corners or an authored key, not attempted here.
- Glasses (stage 7) NOT built — they come last, only after the no-glasses likeness
  is shown. Tails keep/hide call NOT decided (Jay's, after he sees them move).
- NOT in the repo (push route blocked — parent's lane). Original
  `daldri_work.blend` untouched; all work on the likeness copy.
