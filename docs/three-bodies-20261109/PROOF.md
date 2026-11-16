# Three Bodies, Same Day — biology individuality proof (2026-11-16)

Identical schedules, three different biology profiles. Same 650 mL lunch,
same workout, same bad rich meal, same 400 mL water + drive. Numbers on each
panel are HERS.

## Deliverables (this PR)
- `three-bodies-proof-20261116.mp4` — 15.1 s, 1800x1324, 20 fps, h264.
  Holds the 5 sheets, 3 s each: meal, workout, bug, road, meal before/after.
- `sheets/` — 5 proof sheets (1800x694, meal before/after 1800x1324).
- `stills/` — all 15 source stills (600x600), Adri / Megami / Kiriko x
  meal_before, meal, workout, bug, road.

## How it was finished (lane: ~/workspace/_three-bodies-20261109/)
Adri's 5 stills existed from Nov 9. Megami + Kiriko had NEVER captured: the
harness could not load their GLBs — both use EXT_meshopt_compression and
`cmp.html` never registered a decoder (`setMeshoptDecoder must be called
before loading compressed files`). Fix, harness-only: copied the MIT
meshopt_decoder.js (from ~/workspace/bcz-qc/vendor/) into `www/` and called
`loader.setMeshoptDecoder(MeshoptDecoder)` before load. Decode is lossless;
no model was touched.

Adri's Nov 9 stills were re-captured under the current harness (they predated
the Life Cut set dressing — the shirt — so the set is now one harness version
for all three women).

## Dressing fixes (harness `www/cmp.html`, dressing only, no model touched)
- Shirt cylinder too small for Kiriko's bust: both breasts exposed in
  meal_before/meal. Enlarged shirt 0.228/0.268 -> 0.32/0.34, cap 0.228 ->
  0.32, hip 0.205/0.20/0.20 -> 0.27/0.26/0.30.
- Bare buttock/outer-thigh still showed below the hip hem. Hip enlarged
  again: 0.27/0.26/0.30 -> 0.35/0.34/0.44.
- Enlarged cap dome then hid Megami/Kiriko's faces from the face camera.
  Cap flattened (scale.y 0.55 -> 0.22) then narrowed (radius 0.32s -> 0.18s).
- Face camera aimed at the head-bone origin (neck base), ~0.15 m below the
  face centre for the 2 m models. Added per-model `faceLift` (Megami 0.15;
  Kiriko 0 — a lift sweep 0/0.05/0.10/0.20 proved her face cannot be
  recovered by lifting; see residuals). Also added `?lift=` URL override
  for tuning.

## Named residuals (seen with own eyes, shipped as-is)
1. Kiriko bug panel: face hidden behind the shirt dome from the face camera
   (teal + vomit-stream blob). Telemetry carries her panel. A lift sweep
   proved no camera height recovers it; fixing it needs the shirt top
   lowered for the bug frame or a different bug camera — lane-design work,
   not done here.
2. Megami bug panel: head/hair visible, face partly hidden behind hair
   strands, washed-out. Adri bug panel: full face, best panel of the set.
3. Belly-protrusion deformation is NOT visible — the shirt covers the torso
   in every meal still. The meal claim rests on the telemetry numbers
   (Adri 12.6 mm / Megami 12.5 mm / Kiriko 12.4 mm peak protrusion).
4. Megami/Kiriko arms rest in T-pose (harness never poses arms; Adri's
   rest pose is arms-down). Megami's hand renders grey/splotchy (model
   texture). Head cropped at the top edge for 2 m Megami in meal/road
   (anchor-relative cameras).
5. The dressing is a crude bell (big teal shirt + grey hip cylinder), not
   fitted clothing. The flattened cap reads as a thin disc at chest height
   in front views.

## Proof checks
- All 15 stills + 5 sheets + video own-eyes checked frame by frame.
- Video: ffprobe 15.1 s / 1800x1324 / 20 fps / h264, 661,706 B, full-decode
  clean. sha256 98500000f992f463f1ee8f7fccabce8085ad73e9b46fde89c9bde569bb703564.
- Copies in ~/workspace/your_files/: three-bodies-proof-20261116.mp4 +
  sheet_*.png.
