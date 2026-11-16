# W15 — Vielra mapping + face (CEILING Phase 3)

Vielra is #3 in the standing top five. This lane measured her from her own
in-repo source files, audited her 1,965 served morphs, built the per-model
ARKit-52 face-driving mapping table on the STACK-RANKED defect-5 spine
(MediaPipe Face Landmarker 478 pts + 52 ARKit + three-mediapipe-rig MIT;
mapping tables own-built, Adri first), and proved it with a fresh own-eyes
video: Vielra driven by the Adri ARKit-52 cycle take, before (neutral) vs
after (driven), judged against the source.

## D-MAP §7 — what was pulled in vs built, and why

### Pulled in (with licence)

| Item | Source | Licence |
|---|---|---|
| Vielra served GLB (`examples/vielra/Vielra.glb`, 20,993,740 B, sha256 `2e2890c6…`) | in-repo, SmutBase release | CC0 1.0 (BBiyagi via SmutBase) |
| Vielra source blend (`Vielra.blend`, 90,450,047 B, sha256 `c03b21e6…`, release `model-intake-20261108`) | in-repo release | CC0 1.0 |
| MediaPipe Face Landmarker (`face_landmarker.task`, mediapipe 1.2.3) | Google, vendored in-repo tooling | Apache-2.0 |
| Adri ARKit-52 cycle take (`adri-face-keys-cycle-20261108.mp4`, 418 frames @ 10 fps, 600×600) | in-repo, own earlier lane | own work |
| Adri retarget pattern (`track/retarget.py`: SavGol smoothing, head pose from the tracked matrix) | own earlier lane | own work |
| three-mediapipe-rig method (ARKit-52 interchange spine) | STACK-RANKED defect 5, MIT | MIT |

No pull was needed for Vielra herself: her perfect pack is her OWN source
package, already in-repo (R6). Licence never gates studying a method; every
licence is logged honestly next to its item, above.

### Built ourselves (and why)

- **`arkit52_vielra.json`** — the ARKit-52 → Vielra mapping table (51 mapped /
  1 candidate / 0 unmapped; Adri's table is 47 / 4 / 1). Own-built because no
  per-model table exists for any model except Adri's, and Vielra's rig is
  Rigify, not Adri's. Axis/sign/gain are PICKED from headless Blender probes,
  not hand-guessed: probe2 (DEF rotations), probe6 (DEF translations,
  centroid displacement per 1 cm), probe3/4 (source-blend control
  rotation/translation). Two layers: `glb_def` (the shippable path — the
  served GLB carries DEF bones and no constraints, so a three.js runtime
  poses DEF bones directly) and `blender_control` (the authoring path).
- **DEF translation, not rotation, for patch bones.** The v1 table drove
  DEF-bone rotations (probe2); the test stills showed browInnerUp FOLDING
  the nose bridge. Probe6 showed a 1 cm DEF translation moves the bone's own
  patch ~5–10 mm in a clean direction, while rotations on patch bones are
  weak/mixed. Jaw and eyes stay rotation-driven (hinge / eyeball).
- **`retarget.json`** — the take retargeted to Vielra: 209 frames (every 2nd
  of 418) of 52 channel values + head pose. MediaPipe blendshapes carry a
  per-face baseline (Adri's brow SHAPE reads ~0.9 raised the whole clip —
  her rest brows are high-arched, visible in the source frames), so each
  channel is baselined to its median, normalised by (max − median), and
  passed through a 0.25 dead-zone that kills baseline wander and cross-talk
  while real label peaks pass. 12 of 52 channels peak cleanly in their own
  label slot (jawOpen, browDown L/R, browInnerUp, eyeBlink L/R, eyeSquint
  L/R, eyeWide L/R, mouthShrugUpper, mouthUpperUpRight); the rest of the
  take is cross-talk and Adri-rig limits, carried faithfully, not invented.
- **`vielra_measure.md`** — the measurement + morph audit (this lane).
- **Proof video** — `vielra_face_proof.mp4` (1800×600, 10 fps, 20.9 s,
  209 frames): [SOURCE Adri cycle | VIELRA BEFORE neutral | VIELRA AFTER
  driven]. Rendered in Blender 5.2.3 headless, Workbench engine (EEVEE is
  ~45 s/frame here and blows out the exposure; Workbench is ~3 s/frame with
  the correct skin tone).

## Measured (this lane, 2026-11-16)

- Served GLB: 57,834 verts / 93,010 tris, 8 meshes, 8 skins × 920 joints
  (distinct 920: MCH 340 / bare 235 / ORG 174 / DEF 171), 0 animations,
  26 images, glTF-Transform v4.5.1, `EXT_meshopt_compression`.
- Morphs RAW 1,965 = 218 names × 9 primitive slots + "Key 1" ×3. UNIQUE
  morph names: 219.
- Morph audit (219 unique, camelCase-aware): **expression 0** / mouth-adjacent
  1 ("tongue") / body 179 (anatomy-region 64, shape/other 115) / corrective
  37 (XtPM_* 35 + 2 "Fix") / unclassified-orphan 2 ("Key 1", "Key 218").
  **Zero face/expression morphs** — the 1,965 count is body/anatomy morphs,
  not face. The ARKit-52 mapping is therefore bone-driven, like Adri's.
- DEF face bones 98. Distinct control bases 189. Breast DEF-breast.L 761
  verts / R 757 verts (Blender-measured — closes R6 gap 4). NO butt/glute
  joints (confirms R6 gap 3).
- Source blend: body of elf 219 shape keys (relative, **0 shape-key
  drivers**), rig.015 920 bones, metarig.014 174 bones, 0 actions. No morph
  is joint-driven in the source either — corrective role is by name/function
  only. Source images: 39 total, 0 packed, 36 missing (`//textures/`
  relative paths) — source-blend renders would be untextured; the GLB
  import (embedded textures) is the render path.
- Face forward is −Y in Blender coords; head ≈ (0, 0.013, 1.347), eye
  height z ≈ 1.416.

## Honest gaps (do not present as done)

- **Right eyeball missing from the served GLB.** `eye.003` is only the left
  eyeball (all +X, 384 verts); the source blend carries a Mirror modifier
  that the `export_apply=False` GLB export dropped. The proof render
  re-adds the Mirror at render time only (documented in the render scripts);
  the served GLB itself is unchanged. The mirrored eyeball renders
  correctly (pale grey-blue iris, verified alone).
- **"tongue" morph is a measured no-op**: 0.0 mm displacement on
  tongue-region verts at value 1.0. It is NOT mapped as a driver; tongueOut
  drives DEF-tongue bones (forward 9.76 mm/cm) and parts the mouth slightly
  so the tip shows.
- **0 source shape-key drivers** — nothing in the source links morphs to
  joints; the corrective audit is by name/function only.
- **cheekPuff is weak by design**: 4 mm creased the nasolabial fold into a
  crack; 2 mm on the B row only reads as a natural fold. The T row is
  dropped from the mapping.
- **mouthFunnel is the only candidate** (shares pucker controls, Adri
  pattern). Everything else in the glb_def layer is mapped.
- **The take limits the proof**: Adri's rig moves only some channels
  visibly (mouthSmile reads 0.000–0.015 in the track — her smile doesn't
  move her lips), and MediaPipe cross-talk puts some mouth motion on the
  wrong labels. The AFTER panel transfers what the take contains; it does
  not invent expressions Adri never made.

## Render-time restores (NOT model changes)

- Mirror modifier re-added to `eye.003` (see above).
- `eyelash.011` hidden — its transparent texture renders as solid white
  bands in both engines in the GLB import.
- Hair off for the proof (matches the bald source take, keeps brows
  readable). No topology was decimated, proxied, or stripped anywhere:
  native topology is the floor.

## Files in this PR

- `docs/build-a-bitch/ceiling/w15/README.md` — this report
- `docs/build-a-bitch/ceiling/w15/arkit52_vielra.json` — the mapping table
- `docs/build-a-bitch/ceiling/w15/vielra_measure.md` — measurement + audit
- `docs/build-a-bitch/ceiling/w15/retarget.json` — driven per-frame data
- `docs/build-a-bitch/ceiling/w15/vielra_face_proof.mp4` — proof video

Lane workdir (scripts, probes, test stills, checkpoints):
`_ceiling-100-20261116/build/w15-vielra/` (not in this PR).
