# ADRI ANUS PROOF — PROOF REPORT (merged model)
Date: 2026-11-18 (renders ~02:10–03:30 EST). Lane: render-only proof. No physics
changes, no model edits, no PR. Parent gates the videos and does the PR after.

## Model
- `merge/adri-anus-orifice-merged.glb` — 15,076,944 B,
  sha256 `ab18fecf6b9c9477e277bfe853b1e75cf022243cc6c4d196cc54319f257ae2a7`
  (verified MATCH before any work; the released GLB was never modified).
- Proof blend: `proof/adri-anus-proof.blend` (14,899,218 B) — imported merged mesh
  (24,692 verts), SQFX jiggle copied from the GP-restored blend, 4 sphincter bones
  added to 'Adri Rig' (731 joints). Workbench TEXTURE, three-point SUN, 1280×720, 24 fps.

## Method — and the one thing that forced a workaround (read this first)
The SQFX sim **latches `sqfx_rest` at the first evaluated frame and its output
ignores all later armature changes** — measured twice over (diag_latch.py:
orifice stays 1.30 mm at bone-open 1.00 with SQFX live; SIM-LIVE breasts 0.00
f1–18 while SIM-MUTED idle alone moves them 12–23 mm). So the 4 rim BONES
cannot drive the opening inside a SQFX-live clip. This is a Blender-harness
property, not a model defect (in the real engine FSMP + bones compose).
- **Jiggle passes** drive txAnusOpen through a post-sim Geometry Nodes modifier
  (`ANUS_OPEN`, after SQFX): offset = baked radial direction × 7.5 mm × open ×
  (sum of the GLB's 4 sphincter-bone weights). The direction is baked per vert
  from the f1 evaluated (posed-rest) positions, so it is the bone drive's geometry
  in the frame the modifier works in. Equivalence verified, SQFX live:
  open=1 → **x 14.84 / z 25.61 mm** vs the bone drive (SQFX muted) **x 15.55 /
  z 25.60 mm** (z identical; x 0.71 mm / 4.6 % smaller — posed-frame continuous
  radial vs per-bone cardinal radials + live sim). Open schedule in all jiggle
  passes: 0 f1–9, ramp f10–29, hold f30–60, ramp f61–80, 0 f81–96.
- **Spread pass** (SQFX muted) uses the real BONE drive, direct-set per frame
  (mapping A). Keyframes are never used anywhere: NLA tracks on this rig bypass
  action keyframes (the first full pass rendered with a frozen 1.30 mm orifice
  for exactly that reason and was re-rendered). Modifier-input changes need
  `view_layer.update() + update_tag() + dg.update()` to propagate per frame
  (`dg.update()` alone does not).
- Three bugs were found and fixed while building ANUS_OPEN (all in
  `proof/add_anus_open_mod.py`, kept for the record): Vector Math SCALE takes its
  factor on inputs[3], not inputs[1] (wrong link = ~1 m translation, collider
  missed, sim read 0.00); radial direction must come from posed-rest positions,
  not bind-space SPOT (pose translation dominates); Named Attribute defaults to
  FLOAT and averages a vector attribute to a scalar replicated (s,s,s)
  (must set `data_type='FLOAT_VECTOR'`).
- Framing fix: `Icosphere.001` (2 m helper box) was inflating the full-figure bbox
  to 2.76 m; excluded + hidden. Full bbox is now 1.79 m; figure fills ~92 % of
  frame height in the full pass.

## Results — measured from the renders

### 1. Full-figure pass (GP control slap, breasts_L aim) — 96f
- `jiggle/full/adri-anus-full-96f.mp4` (136,884 B; ffprobe 1280×720, 24 fps, 96f)
- **Breasts_L peak 29.86 mm @f24** (GP control 30.21 @f22 — reproduced within
  0.35 mm; peak frame shifted f22→f24). Control number reproduced on the merged model.
- Glutes under the control (chest-aimed) slap: peak **12.55 mm @f26** (mean 0.56),
  a genuine propagating wave f25–33 (5 → 138 verts >2 mm), not a single-vert
  artifact. Mean stays low (peak mean 2.62 @f29) — the bulk glute motion from a
  chest slap is small; the direct glute slap below is the real glute proof.
- Orifice: x **1.30 @f1 → 14.84 @f30–60 → 1.30 @f80–96**; peak 14.89 @f34;
  z 11.39 → 25.61 → 11.39. Open/close arc works in the render.
- Visibility (orifice-centre pixel, projections.json): front camera — orifice on
  the far side, occluded by the body in all frames (expected, not a failure).

### 2. Zone close-up (rear, glute-aimed slap) — 96f
- `jiggle/zone/adri-anus-zone-96f.mp4` (224,706 B; 1280×720, 24 fps, 96f)
- **Glutes peak 48.50 mm @f21** (mean 8.13 at peak), 47.04 @f22, 36.07 @f24,
  decaying 7.71 @f36 → 0.03 @f96 — a real jiggle arc. Breasts spillover 14.46 @f25.
- Orifice: x 1.30 @f1 → 14.84 @f29–60 → 1.30 @f96 (same arc as full).
- Visibility: orifice-centre pixel DARK (RGB 71–79,51–57,43–48) in **all 17
  sampled frames** (every 6th + last) — even closed, the 1.3 mm slit's dark bore
  resolves at this distance. Attached through the whole clip: yes.

### 3. Rear full-figure pass (glute-aimed slap) — 96f
- `jiggle/rear/adri-anus-rear-96f.mp4` (129,642 B; 1280×720, 24 fps, 96f)
- Same sim as zone (camera-independent): glutes **48.50 mm @f21**, breasts 14.46
  @f25, orifice 14.84 @f29. Rear camera explicit +y (0.02, 2.94, 0.86).
- Visibility: centre pixel SKIN while closed (f01–13), **DARK once open ≥ ~8 mm**
  (f19–67, RGB 60–64), SKIN again when closed (f79–96). Visibility tracks the
  opening exactly.

### 4. Spread re-shoot (cheeks parted, SQFX muted, bone drive) — 48f + CYCLES stills
- `spread/adri-anus-spread-48f.mp4` (235,252 B; 1280×720, 24 fps, 48f)
- Spread shape key: 2,839 body + 784 orifice verts, 10 mm/side. Camera = spread_diag
  framing (dist 1.15, lens 50).
- Orifice x: **1.30 @f1 → 19.26 @f24 (spread only, sphincter closed) → 32.78
  @f40–48 (spread + open)**; z 11.39 → 11.34 (spread) → 25.53 (open).
  The spread alone parts the ring to 19.26 mm; spread + open reaches 32.78 mm.
- Visibility: centre pixel SKIN closed (f01), DARK-REDDISH at 5.95 mm (f07),
  DARK (RGB 84–88) through the open arc (f13–48).
- CYCLES stills (32 samples): `spread/spread_rest_cycles.png` (1,228,105 B),
  `spread/spread_open_close_cycles.png` (1,390,757 B).

### Combined video
- `jiggle/adri-anus-jiggle-combined-288f.mp4` (489,610 B; 1280×720, 24 fps, 288f)
  = full + zone + rear concatenated.

## Containment read
- **Attached through the whole clip: YES, all four passes.** The orifice moves
  with the cheeks in every frame (zone filmstrip: the orifice spot stays centred
  through the slap and the open/close arc; no frame shows it drifting off the body).
- **See-through slot: NO.** The interior reads dark in every open frame (zone,
  rear, spread pixel checks + own-eyes); the cap holds — no background ever shows
  through the bore. CYCLES close-up shows the dark bore + purple interior + cap
  shadow at the back.
- **Clipping: NO** — no body part phases through the orifice or the cheeks in any
  viewed frame; the ring stays seated in the cleft through the 48.5 mm glute hit.

## Frame-level observations (own-eyes gate — dense filmstrips every 6th frame
## + full-res key frames: full f22/f30, zone f01/f22/f30, rear f30, spread
## f01/f24/f48, CYCLES rest + open close-up)
- The orifice reads as a **real orifice with depth** in every rear/zone/spread
  frame: closed = puckered slit with a dark bore; open = dark hole with reddish
  interior. The spread arc (f01 closed pucker → f24 cheeks parted → f48 wide open
  with dark interior) is the clearest proof in the set.
- The cheeks **visibly jiggle with the orifice**: zone f22 vs f01 shows the buttock
  silhouette and cleft shape clearly deformed by the slap; the orifice opens and
  closes in sync with the cheek motion (metrics + filmstrips agree).
- Full pass: textured, bald (model state), framing tight (~92 % of frame height);
  chest slap deformation visible at f22; no spikes, no missing limbs.
- Rear pass: full-figure rear, framing tight; orifice a small dark spot at the
  cleft when open (visible at full-figure distance, confirmed by pixel check).
- **RESIDUAL — faceting (honest, the main defect): the orifice region is visibly
  faceted at close-up size.** Angular creases/folds radiate from the orifice in
  ALL zone frames including f01 (static geometry, not a sim artifact — the
  build/merge "ring paler/flatter + cleft faceting" carried over). At spread+open
  the ring/tube read as hard triangular facets and flap-like folds ("torn paper")
  rather than smooth sphincter tissue. The CYCLES open close-up (0.45 m) exposes
  it most: the tube's ring segments read as stepped ledges and the ring as angular
  shards. At the proof distances (zone 0.55 m, spread 1.15 m) the orifice still
  reads as a real hole, but the surrounding tissue does not look smooth. This is a
  model-geometry residual, not a render artifact — a smoothing/densification pass
  on the ring/tube would be needed to remove it (out of scope for this lane).
- **RESIDUAL — idle frozen:** the SQFX sim latches the armature pose at f1, so the
  body does not idle-sway during the jiggle clips (pose is static except the slap
  + the opening). This is the same behaviour as the GP control videos.
- **RESIDUAL — control peak frame:** breasts_L peak lands @f24, not @f22 as in the
  GP control (29.86 vs 30.21 mm — within 0.35 mm, but the peak frame shifted by 2).
- **RESIDUAL — open diameter:** the modifier reaches x 14.84 mm vs the bone
  drive's 15.55 mm (z identical at 25.61 vs 25.60). The 0.71 mm shortfall is the
  posed-frame continuous-radial approximation; reported, not hidden.

## Web proof (attempted — browser now works)
- The GP lane's blocker is GONE: Playwright `chromium_headless_shell-1243` launches
  fine. `/tmp/gp-harness` was wiped by a VM restart and the GP `web/` dir is empty,
  so the viewer was rebuilt minimal from vendored local files (no CDN):
  `proof/web/viewer.html` + local `three.module.min.js` + `GLTFLoader.js` +
  `BufferGeometryUtils.js`, serving a sha-verified copy of the released GLB.
- `proof/web/web_rear_wide.png` (230,712 B) + `proof/web/web_rear_close.png`
  (374,000 B): the merged GLB loads and renders textured in the headless browser
  (bind T-pose, rear view). The close-up (0.55 m) shows the orifice unambiguously
  as a real orifice — a distinct round opening with a dark bore and a visible rim
  at the cleft centre. The wide shot shows it as a small dark spot at the cleft.
- Two web-debug findings (in the viewer, for the record): `Box3.setFromObject`
  returns a wrong 0.41 m box for this skinned GLB (fix: `frustumCulled = false` on
  all meshes — without it only the low rear camera rendered anything); the second
  same-page navigation screenshots blank unless the close-up is shot first
  (texture/load timing — the capture script shoots close-up first now).
  `proof/web/grid_*.png` are the debug shots from that diagnosis.

## Files (proof/)
- Blend: `adri-anus-proof.blend` (14,899,218 B)
- Videos: `jiggle/full/adri-anus-full-96f.mp4`, `jiggle/zone/adri-anus-zone-96f.mp4`,
  `jiggle/rear/adri-anus-rear-96f.mp4`, `spread/adri-anus-spread-48f.mp4`,
  `jiggle/adri-anus-jiggle-combined-288f.mp4` (all 1280×720, h264, 24 fps)
- Frames: `jiggle/{full,zone,rear}/seq_*.png` (96 each), `spread/spread_clip/seq_*.png` (48)
- Metrics: `jiggle/*/metrics.json` + `projections.json`, `spread/spread_metrics.json` +
  `spread_projections.json`
- Filmstrips: `jiggle/*/filmstrip_*.png`, `spread/spread_clip/filmstrip_01.png`
- Stills: `spread/spread_rest_cycles.png`, `spread/spread_open_close_cycles.png`,
  `web/web_rear_wide.png`, `web/web_rear_close.png`
- Scripts: `proof_jiggle.py`, `proof_spread.py`, `build_proof_blend.py`,
  `add_anus_open_mod.py`, `visibility_check.py`, `encode_and_strips.sh`,
  `web_capture.py`, `web/viewer.html` (+ diag_*.py probes)
- Validation vs physics: consistent with `physics/validation.json` — geometric opening
  comes from the rim bones (here via the equivalent modifier), tet follow-through only;
  measured open 14.84 mm (modifier) / 15.55 mm (bones) vs design ~15–20 mm.

## Verdict for the parent gate
The proof claims HOLD: the anus is visible as a real orifice with depth in all
rear/zone/spread views; it opens (1.30 → 14.84 mm jiggle, 32.78 mm spread+open)
and closes back to 1.30 mm; it jiggles with the cheeks (glutes 48.50 mm direct
slap, 12.55 mm under the control slap) and stays attached with no see-through.
The control number is reproduced (29.86 vs 30.21 mm). The one honest defect is
the faceting of the orifice region at close-up size — it reads as a real hole,
not as smooth anatomy, and that is visible in the delivered videos and stills.
