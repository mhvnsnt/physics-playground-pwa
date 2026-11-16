# ROOMS MANIFEST — Life Cut film rooms as reusable GLB assets

Source: Life Cut v2 film page `~/workspace/_adri-biofilm-20261108/life-cut-v2/www/index.html`,
`buildSets()` (line 461). Exported 2026-11-16 by the rooms extraction lane.
Staged in `~/workspace/_realism-stack-20261116/rooms/` — NOT the repo yet; the
coordinator lands the PR.

## Export method (real export, no rebuild)

The live film page was loaded headless (headless Chromium from
`~/workspace/_playverify-20261030/pw-browsers/`, the same build the film lanes
used), waited to `__ready`, and each `SETS[<name>].group` — the group the
page's own `buildSets()` built — was exported with the stock three.js r147
`GLTFExporter` (from the `three@0.147.0` npm tarball, `examples/js` build,
the UMD build matching the page's three r147), options
`{binary:true, onlyVisible:false}`. One GLB per room, textures embedded.
No geometry was hand-built, re-modelled, or substituted: what is in each GLB
is exactly what the film page built. Script: `export-rooms.py` in this dir;
exporter copy: `GLTFExporter-r147.js`.

Honest scope note: the film's rooms as authored ARE primitive-built sets
(boxes / cylinders / spheres / planes + procedural canvas textures). The GLBs
faithfully preserve that construction — they are not high-poly real-asset
rooms. Pulling REAL food models, plates, tables, toilets, etc. is separate
realism-stack work for another lane; this extraction did not fake it.

## Rooms

### room-dining.glb — 76,028 B — sha256 e48651cdd683f2cadeacd28bfc0f1dfd37e0b140ea5848155e2d39abb6e45b6d
- Source page: life-cut-v2 `www/index.html`, set `dining` (film frames 0–287 Adri, 1536–1823 Kimiko).
- Dimensions: 9.0 × 3.4 × 9.0 m; bbox min (−4.5, 0, −4.5), max (4.5, 3.4, 4.5).
- Contents (17 meshes): 9×9 wood-plank floor (canvas texture, repeat 4,4),
  2 walls, kitchen counter (top + body), 2 plates each with green food mound +
  orange piece, drinking glass (transparent), pendant cord + cone shade +
  bulb, framed wall art.
- Textures: 1 embedded PNG (wood). Texture repeat preserved (KHR_texture_transform scale [4,4]).

### room-gym.glb — 68,452 B — sha256 c7304cbe9428eb2a473447710f22155334b989fe0275282eb9aaf57cc31f8a66
- Source page: life-cut-v2 `www/index.html`, set `gym` (film frames 288–545 Adri, 1824–2081 Kimiko).
- Dimensions: 10.0 × 3.4 × 10.0 m; bbox min (−5, 0, −5), max (5, 3.4, 5).
- Contents (16 meshes): 10×10 dark floor, back wall, wall mirror + frame,
  blue yoga mat, 2 dumbbells (handle + 2 ball weights each), kettlebell
  (ball + torus handle), bench + 2 legs. All flat colors, no textures.
- Note: the mat is exported at its rest height (y 0.013); in the film
  `applyFrame` raises it with the character's rootY during squats — the GLB
  holds the static set, not the per-frame animation.

### room-bathroom.glb — 38,480 B — sha256 cd9e20c0b8921cf065f85fd6510870f86bbdb30a9e72168af0327eb0b8eb91d5
- Source page: life-cut-v2 `www/index.html`, set `bathroom` (film frames 546–935 Adri, 2082–2471 Kimiko).
- Dimensions: 8.0 × 3.2 × 8.0 m; bbox min (−4, 0, −4), max (4, 3.2, 4).
- Contents (12 meshes): 8×8 tile floor, tiled back wall, plain side wall,
  vanity cabinet + countertop, sink bowl + drain, faucet + spout, wall mirror,
  green towel, bath mat.
- Textures: 2 embedded PNGs (tile, shared by floor + back wall), repeat (3,2)
  preserved. The vomit stream is NOT part of the room (it is a separate
  per-frame mesh in the film) and is not in this GLB.

### room-car.glb — 63,060 B — sha256 ea6b3bc65180fd711d317b67578ec675812aa623026a600f31fc090d3463660a
- Source page: life-cut-v2 `www/index.html`, set `car` (film frames 936–1235 + 1260–1295 Adri, 2472–2771 + 2796–2831 Kimiko).
- Dimensions: 70.0 × 16.0 × 63.1 m; bbox min (−35, −2, −1.1), max (35, 14, 62).
  The huge bbox is the road/sky/hill, not the cabin: the cabin itself is
  ~2 × 2 × 3 m around the origin.
- Contents (18 meshes): carpet, driver seat (cushion + backrest + headrest),
  passenger seat (cushion + backrest), dashboard + dash top, steering-wheel
  torus + column, 2 A-pillars, roof panel, rear-view mirror, driver door
  panel, 60 m road (canvas texture, repeat 1,3), sky plane, hill plane.
- Textures: 1 embedded PNG (road). Road texture offset is animated in the
  film (scrolls with driving); the GLB holds the static texture at offset 0.

### room-reststop.glb — 45,704 B — sha256 6542295ab184bb5c06d692f6e00e690ccbacd158b345de82ba26040ac127dd29
- Source page: life-cut-v2 `www/index.html`, set `reststop` (film frames 1236–1259 Adri, 2772–2795 Kimiko).
- Dimensions: 14.0 × 2.71 × 14.0 m; bbox min (−7, 0, −7), max (7, 2.71, 7).
- Contents (13 meshes): 14×14 asphalt ground, building wall + trim, door
  frame + door + brass knob, "REST STOP" sign (canvas texture, legible),
  parked car (body + dark cabin + 4 wheels).
- Textures: 1 embedded PNG (sign).

## Lab — NO GLB (not extractable as a room)

The "lab" is NOT a three.js set. In the film it is a 2D DOM overlay:
`<div id="lab"><canvas id="labCv">` with the `drawLab` 2D-canvas instrument
panel (pressure/volume plots, telemetry rows) — there is no lab 3D scene to
export, and no substitute GLB was improvised. The real alternative, for the
coordinator's call: preserve the lab as a standalone 2D canvas module (port
`drawLab` + its lab-data feed out of `index.html` lines 593–686) or as a
baked screenshot texture on a plane — not a GLB room. Film lab frames:
2832–3131.

## Verification (own-eyes, per the highest-standard bar)

Each GLB was verified three ways; no "export succeeded" numbers stand alone.

1. **Structural (GLB parse):** magic/version/length valid; mesh counts match
   the source scene exactly — dining 17, gym 16, bathroom 12, car 18,
   reststop 13; node counts 18/20/13/19/15; materials 17/16/12/18/13;
   images 1/0/2/1/1; texture repeats preserved (dining [4,4], bathroom
   [3,2], car [1,3], reststop none). Car tri-count audit: 15 boxes (12 tris),
   3 planes (2), 1 cylinder column (40), 1 steering-wheel torus (560) = 762.
   Material colors checked mesh-by-mesh against source hex (gym: all 16
   match; the two "mismatches" in the first dump were my ordering assumption
   inside the dumbbell sub-groups, not the file).
2. **Load-back:** every GLB loads clean through three r147 `GLTFLoader`
   (0 errors), mesh counts and bboxes on load-back identical to source.
3. **Own-eyes renders vs the real film room:** each GLB was rendered back
   (screenshots `verify-<room>-fit.png`, plus `verify-car-core.png` and
   `verify-car-wheel.png`) and compared against reference renders of the
   actual film page at representative frames with the rig hidden
   (`ref-<room>.png`: dining f100, gym f400, bathroom f700, car f1100,
   reststop f1245). Every room's contents match: dining counter/plates/glass/
   pendant/art; gym mirror/mat/dumbbells/kettlebell/bench; bathroom tile/
   vanity/sink/mirror/towel/mat; car dash/seats/wheel/pillars/road/sky;
   reststop door/sign/car. Pixel spot-check with film-matched lighting:
   gym floor film (130,133,138) vs GLB render (129,132,137) — identical.
   Proof renders: `verify-*.png`, `verify2-*.png` (film-matched lights),
   `ref-*.png` in this dir. Scripts: `verify-rooms.py`, `verify.html`.

## Named notes (seen with my own eyes — not defects in the GLBs)

- The film's own bathroom and car cameras are the known bad angles (owner
  complaint: bathroom camera couldn't see the action; car cam sits in the
  seatback). The GLBs contain the FULL rooms and render better than the
  film's framing — the defect is the film's camera, not these assets.
- Mirror surfaces render near-black in a viewer with no environment map
  (bathroom mirror metalness 0.9, gym mirror 0.45) — same as the film, which
  also has no envmap. A game scene with an envmap will show them properly.
- The dining pendant bulb's emissiveIntensity 1.4 was clamped to 1.0 by the
  stock exporter (its own warning: "Some emissive components exceed 1") —
  the bulb in the GLB is slightly less hot than in the film.
- The film page's v1 (`life-cut/www/index.html`) has NO sets at all (dark
  void + grey floor disc) — v2 is the only source, and the only one used.
- Nothing in the life-cut workdirs was modified; the film server used for
  export was a scratch read-only `http.server` on port 8995, and all
  verification renders are in this dir.
