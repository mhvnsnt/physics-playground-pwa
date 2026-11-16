# PROP-DRIVE.md — MasturHub 109026 cucumber track → Toybox prop

> **⚠ STALE — DO NOT USE THE NUMBERS BELOW AS-IS (2026-11-05).** The object
> track was rebuilt as v2 after Jay called out the v1 regression (tip
> teleports up to 953.8 px/frame). Every number in this document is from
> the **v1** track and does not match the v2 track now in
> `object_track.csv`: length median 386.1 → **350.0 px**, length/face-width
> ratio 1.03 → **0.94**, 20 bursts → **24 bursts**, deepest hold f1946 →
> **f977**, fastest burst f1137–1150 → **f1468–1475**, withdraw f2738–2780 →
> **[2655,2703] + return [2704,2780]**, visibility 88.7% → **81.8%**
> (2,276/2,781). The prop choice (DoggyDong, 0.257 m, L/D 3.21) is a
> shape/size match and is unaffected, but the drive timing, offsets and
> burst list must be **re-derived from the v2 track** before this document
> is used. The render driver in `~/workspace/masturhub-109026-adri-video/`
> reads `object_track.csv` directly, so it already uses the v2 track —
> only this document is stale. See `REPORT.md` § "Object track v2" for
> the v2 numbers.

System-level only: timing, position, angle, phases. No graphic detail.
Track: `object_track.csv` (2,781 rows, frame-aligned 1:1 with `vpose.csv`,
`vface_mesh.csv`, `vface_blendshapes.csv`, `veyes_lips.csv`, `vhands.csv`).
Summary: `object_track_summary.json`. Overlay: `overlays/m109026_object_overlay.mp4`.

## The object track (measured)
- Method: OpenCV HSV green segmentation (H35–95, S40–255, V20–200),
  morph close 11 / open 5, contour area ≥ 3000 px, elongation ≥ 1.5,
  PCA long axis; tip = endpoint farther from the hand centroid
  (`vhands.csv`), else continuity; tip-flip correction post-pass; median-5
  smoothing on visible runs only. No learned detector was available in the
  venv (no ultralytics/torch); the method was verified on sampled frames
  (box locks the object at f725, f1145, f1598) and cleaned with a
  mouth-anchor post-pass (frames >650 px from the mouth AND >400 px from
  the previous good centre were dropped as blanket/poster locks — 10 frames).
  Occluded frames are NOT interpolated: `visible=0`, values −1.
- Visibility: **2466 / 2781 frames (88.7%)**. Segment A f0–90: 87/91.
  Segment B f91–154 (title card): 0/64 — no object, correct.
  Segment C f155–2780 (main take): 2379/2626 (90.6%).
  Occlusion gaps ≥5f in C (18): 209–228, 232–239, 465–472, 684–700,
  744–749, 1318–1328, 1348–1360, 1372–1381, 1399–1406, 1413–1419,
  1507–1511, 1632–1636, 1669–1677, 1707–1711, 1714–1725, 2386–2392,
  2414–2423, 2769–2773. Longest gap 20 frames (209–228).
- Size on screen (segment C, visible frames): length median **386.1 px**
  (p5–p95 173.8–811.9; spread is real foreshortening — the object points
  at the camera, then swings horizontal across the frame), width median
  **187.3 px** (inflated by curvature and gripping fingers; the clean
  shaft width in wider shots is ~110–130 px), angle median 101.1°
  (p5–p95 10.3–170.0 — full range, the object sweeps the whole frame),
  confidence mean 0.845.
- Calibration vs the face (segment C, `vface_mesh.csv` lm234–lm454):
  face width median **373.9 px**. Cucumber median length = **1.03
  face-widths**; median apparent width = 0.50 face-widths.

## Motion phases (stroke bursts = axial tip speed > 6 px/frame, ≥ 8 frames)
20 bursts in segment C:
255–312, 365–454, **531–718**, 758–768, 859–989, 1066–1076, 1137–1150,
1185–1198, 1248–1272, 1442–1477, 1554–1567, 1600–1631, 1741–1826,
1868–1908, **1941–2079**, 2326–2333, 2438–2491, 2531–2540, 2573–2581,
2711–2719. The act is episodic — bursts with holds/repositions between,
no single tempo. Alignment with the O-series: f570 (funnel 0.5265) and
f619 (press 0.6173) both sit inside burst 531–718; f1145 (roll 0.8971)
sits inside burst 1137–1150; the pucker peak f725 (0.9994) lands just
after burst 531–718 ends — a hold right after a burst.
- Deepest hold: **f1946** — tip–mouth distance 6.6 px, pucker 0.9567,
  jawOpen 0.0011. (Still: `overlays/obj_still_f1946.jpg`.)
- Fastest stroke burst: **f1137–1150** — median axial speed 32.6 px/frame,
  peak smoothed 53.3 px/frame. (Still: `overlays/obj_still_f1145.jpg`.)
- Withdraw: **f2738–2780** — tip–mouth distance rises past 1.5× its
  burst-end value and stays there to the end of the clip.
  (Still: `overlays/obj_still_f2740.jpg`.)
- Hold windows (tip near the mouth between bursts): use tip–mouth
  distance < 50 px from the track; the longest holds sit inside bursts
  531–718 and 1941–2079.

## Chosen Toybox prop — DoggyDong
- File: `~/workspace/gap-fill-work/stage/blender-exports/DoggyDong_phone.glb`
  (317,124 B; source blend SHA in that folder's MANIFEST.md).
- Measured from its own mesh (GLB POSITION data, parsed directly):
  **length 0.257 m, diameter ~0.080 m, L/D 3.21**, single smooth shaft,
  965 verts, 1 mesh, 1 image (201,453 B texture). Long axis = local Y
  (size 0.056 × 0.254 × 0.105 m).
- Why it fits: the cucumber is a long, smooth, slightly curved cylinder;
  DoggyDong is the only Toybox prop in that shape class at a sane
  real-world scale. Rejected, with reasons: Corncob (0.194 m, L/D 3.76
  but kernel-textured surface — wrong surface); FloorDildo (0.352 m,
  L/D 2.13 — far too thick, plus a floor base); DoubleEnder (14.466 m
  raw export — unnormalised scale, and double-headed — wrong shape);
  HorseDilder (4.017 m raw export — unnormalised, horse-shaped — wrong
  shape); MagicWand (0.773 m, L/D 4.16 — a wand, wrong class);
  BaseballBat (0.794 m — wrong class); Sharpie (0.139 m — far too small).
- Proportion check: prop diameter / head width ≈ 0.080 / 0.15 ≈ 0.53;
  cucumber apparent width / face width = 0.50. The prop's thickness
  matches the on-screen object within measurement error. Prop length
  0.257 m vs a real cucumber ~0.20–0.25 m — same class, no rescale needed
  for length; the drive below handles apparent length by tilt.

## Drive mapping (for the render pass — no render in this job)
Frame indices are identical to the track CSVs (29.97 fps). Prop hidden
in segment B (f91–154); visible in A (87/91) and C (2379/2626); during
occlusion gaps the prop holds its last good pose — never invents motion.
1. **Tip anchor:** the prop's TIP sits at the tracked tip position.
   Tip target in the render = Adri's mouth position + the tracked
   tip–mouth offset for that frame (from `object_track.csv` tip_x/tip_y
   and the mouth centre in `vpose.csv`), converted to scene units.
2. **Angle:** rotate the prop about the camera axis so its long axis
   matches `angle_deg` for that frame (0–180°, y-down in frame space;
   convert sign for Blender's y-up). The base end points away from the
   mouth, along the tracked axis.
3. **Apparent length (depth cue):** the track is 2D — there is no depth
   channel. Foreshortening is the only depth cue: set the prop's
   out-of-plane tilt so its projected on-screen length equals
   `length_px / face_width_px × Adri's on-screen face width`
   (median ratio 1.03 face-widths; per-frame `length_px` from the CSV,
   per-frame face width from `vface_mesh.csv` lm234–lm454). When
   `length_px` is short the prop points toward the camera; when long it
   lies across the face plane. Never stretch the prop mesh — tilt only.
4. **Hold vs stroke:** during the 20 burst windows the prop moves with
   the axial tip speed in the track; between bursts (tip–mouth < 50 px)
   it holds near the mouth with only the small tracked drift. The
   hand drives the base: the base end follows the tracked hand centroid
   (`vhands.csv`) where a hand is detected; where no hand is detected
   the base follows the tracked axis from the tip.
5. **What is NOT driven:** no depth/pressure/contact is claimed for
   occluded frames; the person's body below the shoulders is not visible
   in this clip and is never inferred; the face/pose/hands come from the
   existing tracked CSVs, not from this track.

## Files
- `object_track.csv` — frame, x, y, x_norm, y_norm, length_px, width_px,
  angle_deg, tip_x, tip_y, base_x, base_y, visible, confidence.
- `object_track_summary.json` — visibility, gaps, stats, bursts, key frames.
- `overlays/m109026_object_overlay.mp4` — 2,781 frames, 1280×720,
  92.79 s, green box + red tip + 30-frame trail + frame/visibility label.
- `overlays/obj_still_f0725.png` (existing, pucker peak),
  `obj_still_f1145.jpg` (fastest burst), `obj_still_f1946.jpg`
  (deepest hold), `obj_still_f2740.jpg` (withdraw).
- Tracker: `/tmp/track_cucumber.py` (v1 logic + mouth-anchor cleaning
  in `/tmp/analyze_cuke.py`); probe/verification frames in `/tmp/cuke_probe/`,
  `/tmp/cuke_check_f*.jpg`.
