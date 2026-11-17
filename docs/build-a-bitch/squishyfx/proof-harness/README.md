# SquishyFX proof harness v2 (P3, 2026-11-16/17)

Re-renders the SquishyFX proofs to the professional bar. The SquishyFX
system itself (PR #205) is untouched — this is the proof harness only.

## The bar (binding, every shot)

- TEXTURES ON — the models' real embedded textures, always.
- FULL FIGURE head-to-feet (head never cropped) + a zone shot — both in
  one video.
- 720p minimum, 24 fps minimum, three-point lighting, no blowout, no
  black void.
- BODY UNOBSTRUCTED — where clothes cover the proven zone, the proof is
  shot garment-hidden (owner rule 2026-11-16).

## Blender (`blender/proof_model_v2.py`)

Based on B1's `proof_model.py` (same slap keys f18-21, same zone aim,
same metrics pass) plus:

- 1280x720, Workbench TEXTURE (EEVEE renders BLACK headless — tested,
  settled; do not re-test), three-point SUN light + mid-grey world.
- TWO passes per model (full-figure bbox camera + zone close-up),
  96 frames each, ffmpeg-concatenated to one 192f / 8.0s @24fps video.
- Garment-hide map: megami-v25 Top/Bottom; megami-3b
  Belt/Body Suit/Bottom/Pantie/Pantie 3/Bra/Bra (2)/Top.
- One Blender process per pass (`P3_PASS=full|zone|both`) — two blend
  loads in one process OOM-killed adri-3b's zone pass at f68 (6 GB cell).
- `full_cam` sets `sensor_fit='VERTICAL'` — Blender's default AUTO fit
  gives only ~16.1 deg vertical half-angle at 16:9, ~15% less height
  than the distance formula assumes; Scarlett (tallest bbox, 2.32 m)
  lost her feet before this fix.
- megami-3b special case: every accessory mesh in that blend stores
  geometry in a normalized +/-1 space, so the union bbox is a 2 m cube
  and any camera lands in the accessory cloud. The full-figure bbox
  comes from the Parvati Mesh evaluated bbox, the facing falls back to
  behind when the aim out-vector is degenerate, and ALL meshes except
  Parvati Mesh are render-hidden (the sim is untouched). The figure is
  bald in the proof — the hair meshes are part of the un-posed cloud.

Run: `blender/run_batch.sh [tag ...]` (resumable; skips finals that
exist). Blender binary: `~/workspace/tools/blender-5/blender-5.2.3-linux-x64/blender`,
recipe `xvfb-run -a env -u PYTHONPATH blender -b --factory-startup --python <script>`.

## Web (`web/harness-v2.html`, `web/capture_v2.py`)

`harness-v2.html` is a copy of B2's harness (the shipped files are not
modified): lights toned down (Hemi 1.1->0.7, key 1.2->0.9, fill
0.5->0.35, rim 0.9->0.6; total 3.7->2.55), new `__setCamFull()`
(full-figure from the model bbox), `__zoneBox()` / `__meshBoxes()` /
`__hideMeshes()` for the garment-overlap test.

`capture_v2.py`: two passes per model (full-figure glute slap + zone
glute slap, 3 s each @30fps) concatenated to one 6 s video. Single page
load per model + `__resetSim` between passes (a second GLB reload
OOM-kills the tab — B2's known pattern, re-hit in the v2 pilot).
Resumable per pass. Served web is HELD for the P1 served-morph-repair
lane — do not re-shoot it here.

Run: `web/run_web_batch.sh [model ...]` (sequential, resumable), with
the harness served on :8902 (`web/restart_server.sh`).

## Results (v2 re-renders, 2026-11-16/17)

Blender (1280x720 @24, 8.0s) — peak re-runs reproduce B1 except Adri:
adri 30.21mm (B1: 47.47 — variance, flagged), adri-3b 12.46,
kiriko 25.87 (EXACT), kiriko-3b 11.82, madelyn 16.24, megami-3b 58.72
(EXACT), megami-v25 13.10 (EXACT), scarlett 24.68 (EXACT).

Web (1280x720 @30, 6.0s, glute slap): adri peak 42mm, kiriko 30mm,
scarlett 30mm, madelyn 30mm, megami-v25 30mm (FLAGGED partial — the v25
GLB has unskinned meshes that float at bind pose and merged garments
the bbox test cannot hide; see the per-video report).

Videos live in `~/workspace/your_files/` (`sqfx-<tag>-proof-v2-20261116.mp4`,
`sqfx-native-b2-<model>-glute-slap-v2-20261116.mp4`); per-video reports
in the P3 workdir `reports/`.
