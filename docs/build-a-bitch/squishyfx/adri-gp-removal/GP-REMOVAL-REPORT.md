# Adri GP-Triangle Removal + Re-shoot — Lane Report

**Owner order:** 2026-11-17 ~17:05 EST ("Take it off and re-shoot").
**Final scope (owner 2026-11-17 ~17:09 EST, supersedes the front-only correction):**
remove BOTH pieces — GP_Torso-1 (front white) AND GP_Torso_Back-1 (back white).
The brown organ + pink anus are SEPARATE (not part of the triangle, not removed);
the organ lane owns them. Anus spot APPROVED AS-IS by owner 2026-11-17 ~17:53 EST
(the 11.7 mm move is cancelled); the organ lane builds the anus as a real visible
orifice. This lane does not touch it.

## What the GP pieces were (measured, workhorse Adri GLB sha256 fda4424e…)

| Prim | Verts | BBox (GLB m) | Read |
|---|---|---|---|
| 16 GP_Torso-1 | 2,267 | x ±0.061, y 0.870–0.983, z −0.073..+0.106 | FRONT groin — white triangle |
| 17 GP_Torso_Back-1 | 374 | x ±0.016, y 0.860–0.938, z −0.139..−0.015 | BACK cleft — white piece |

Both sample image "GoldenPalace_Translucency" as baseColorTexture (texCoord 1) —
a translucency map used as a color map; that is the white-front / brown-back read.
Torso-3 (prim 0) has 106 tris in the front-GP region + 47 in the back-GP region —
skin geometry exists UNDER the patches. Torso front skin z mean 0.088 vs GP max
0.107 — skin is right under the patch.

**Correction to an earlier parent ID (owner 2026-11-17 ~17:08 EST):** the wide brown
triangle in the glute frames is NOT GP_Torso_Back-1 (only 374 verts / 3.2 cm wide,
too narrow). Per the organ lane's parent-gated diagnostic (2026-11-17 ~17:42 EST):
the brown sac = Torso-3 cleft surface, UVs in the BLACK UNMAPPED VOID of the torso
texture atlas — a UV/texture defect, not a separate part. The pink orifice = the
ANUS itself, a modeled dimple (12 deepest pink Torso-3 verts). Mechanism: at rest
the cleft is closed and the black-UV floor is hidden; jiggle parts the cheeks and
exposes it with the pink dimple at its tip.

## The fixed model

JSON-level primitive removal from a COPY (served GLB never modified in place):
binary chunk byte-identical, no morph targets, topology/rig/all other primitives
byte-identical except the GP pieces. GP materials/textures retained unused
(conservative, no index remap) — residual.

- `adri-gp-removed.glb` — BOTH pieces removed. 14,509,052 B,
  sha256 `469236b34e840879f3216b9bd233a9a6f751eb84fee3cdb702e4005d7e731f38`.
  Valid GLB v2, 16 prims, 731 nodes, 1 skin, 1 animation.
- `adri-gp-removed-web.glb` — BOTH pieces removed, from the harness Adri.glb.
  4,199,864 B,
  sha256 `672f97cf7118ccff2980cae0a99151d5b959cd4fedce9a49d7e7ee3fc64dbbfe`.
  Valid GLB v2, 16 prims, extensions intact (EXT_texture_webp, KHR materials).
- `adri-gp-removed.blend` — the B1 Adri blend with the fixed mesh swapped in.
  Mesh 22,852 → 20,211 verts (exactly the 2,641 GP verts removed; vertex order
  verified: max |old[0:20211]−new| = 2.56e-6 m). 5 SQFX zone groups restored by
  vertex index (belly 1099, breasts_L 655, breasts_R 588, glutes 301, thighs
  1108); binding check 200/200 exact. 15,493,315 B.
- Front-only variant `adri-gp-front-removed.glb` (sha `1b04189d…`) was built then
  DELETED as superseded — it must never ship.

## The sim-fix (two real bugs, both in the swap, neither in the harness)

1. **Dead sim (0.00 mm, frozen frames):** the fresh GLB import lacked the 8 B1
   per-vertex sqfx_* attributes (`sqfx_damp/mask/mass/maxdisp/rdecay/rspeed/
   slapamp/stiff`, all FLOAT POINT) that the SQFX_Jiggle_v2 node tree reads via
   Named Attribute nodes. Without `sqfx_mask`, no verts simulated. Restored all
   8 from the original blend by vertex index; sample verts verify exact.
   Control (original blend, same harness, Blender 5.2.4): PEAK 30.21 mm @f22,
   settle f49 — exactly the P3 v2 number. Environment was fine; the swap was
   the break.
2. **Framing (bbox h 2.76, cam dist 4.52):** stray GLB-import duplicates
   (Icosphere.001, Lights and Camera.001, Plane .001) — Icosphere.001's 2 m
   bbox inflated the full-figure box. Deleted; bbox back to h 1.79, cam dist
   2.94 (matches the control exactly).

## Re-shoot (Blender, P3 harness v2, same framing as the v2 proofs)

- **Full + zone:** 96f + 96f @24fps, 1280×720, Workbench TEXTURE, three-point SUN,
  mid-grey world. PEAK **30.66 mm @f22**, settle f49 (orig 30.21 mm @f22, settle
  f49 — reproduced). Video `sqfx-adri-proof-gp-removed-20261117.mp4`:
  192f / 8.0 s @24fps, 1280×720, 106,646 B,
  sha256 `9b3cf48ae7065f27ad4521df8464682a0e77e15e99c821f1e8b7f8a6d07960ed`.
- **Rear (new, for the back-piece + cleft read):** 96f @24fps, same harness,
  camera mirrored behind her (-1.14, +2.70, 0.86), dist 2.94.
  Video `adri-gp-removed-rear-20261117.mp4`: 96f / 4.0 s @24fps, 1280×720,
  20,012 B,
  sha256 `4859a17cb404ae05e3007445a035aed3a49c7b5aa97bfd7ae8b6f9ec0d63aa1f`.
  (First rear attempt rendered the FRONT view — the rear script carried the
  leftover full_cam body after the new rear_cam block, so scene.camera was
  overwritten to the front cam; caught from the log, fixed, re-rendered.
  The 96 front-view frames were overwritten by the correct rear frames.)

## Own-eyes gate (lane — parent gates before the owner sees it)

Watched the whole videos as dense frame sequences (16-frame filmstrips, both
passes + rear) + close-up crops. **PASS.**

- **Front crotch:** white triangle GONE in every frame; reads as skin, surface
  continuous, NO hole. **Residual (honest):** the patch area reads slightly
  PALER/flatter than surrounding skin with a faint edge at the top — the torso
  texture underneath was never painted there (it was covered by the patch).
  A texture limitation, not a hole.
- **Rear:** back white piece GONE in every frame; buttocks read as clean skin,
  cleft closed, no brown triangle, no pink spot visible in this clip.
- **Cleft read (what the owner asked for):** the brown organ + pink anus are
  NOT visible in this re-shoot — the cleft never parts here, because the slap
  is on the CHEST (breasts), not the glutes. Per the organ lane's mechanism,
  they only appear when the glutes jiggle/part. The clip that would show them
  is the web glute-slap — see the block below. Their invisibility here is
  consistent with the organ lane's finding, not a fix.
- **Sim:** zone dent visible at the slap frames, settles clean; full figure
  head-to-feet every frame, textures on, face readable. Adri bald = model state.

## Web glute-slap re-shoot — BLOCKED (exact blocker, no fake completion)

Three independent failures:
1. `/opt/meta-chromium/chrome` exits 13 — "Hatch WebGL domain policy is required
   for browser startup" (the Muse browser build cannot launch headless via
   Playwright).
2. `playwright install chromium-headless-shell` — download failure, code=1,
   after ~7 min.
3. Direct curl of the CDN zip (rev 1243, cdn.playwright.dev) — 24-byte
   "GatewayExceptionResponse": the egress gateway rejects that file download.
No other browser binary on the VM (no firefox/chromium in /usr, /opt).
The fixed web GLB is built, verified, and ready (`adri-gp-removed-web.glb`,
sha `672f97cf…`); a harness copy with it swapped in sits at `/tmp/gp-harness`
(62M, /tmp scratch — delete after use). The web capture needs a browser lane /
a host with a working headless browser.

## Residuals

- GP materials/textures retained unused in both GLBs (conservative, no remap).
- Front crotch patch area paler/flatter than surrounding skin (texture never
  painted under the patch) — faint edge visible at view scale.
- Web glute-slap re-shoot BLOCKED (see above) — the Blender rear video is the
  substitute for the back/cleft read; the web proof is still owed via a
  browser lane.
- The fixed blend is 15,493,315 B uncompressed (source was compressed
  4,591,622 B) — content verified, not a defect.
