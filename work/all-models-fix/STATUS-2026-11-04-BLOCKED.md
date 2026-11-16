# All-models fix — status 2026-11-04 ~14:15 UTC (subagent continuation, NOT landed)

## What is blocked and why (exact)
- A DIFFERENT agent's Blender job is running right now: deformation-work/kiriko/v3
  (kiriko_belly_v3b.blend, Cycles, one process per frame, frames 1,3,...,59; frame 9
  in progress at last check). VM MemAvailable was ~375 MiB with that job running.
  This job's task orders one Blender job at a time (parallel Blender = OOM on this VM),
  so NO Blender was started for this job while the sibling job runs. Do not kill the
  sibling job; resume this job when the Blender window is free.
- Spooki motion render was also interrupted by the VM restart at ~14:02 UTC (systemd
  started 14:02): frames 1-9 exist, frames 10-31 missing, and no Blender process survived.
  The previous agent's render was NOT still running at 14:03 UTC — verified by ps.

## Blender environment lesson (verified this run)
- Plain `blender -b` now aborts with: `Couldn't open libEGL.so.1` — the VM restart
  wiped the system libEGL that the pre-restart render used. apt update hangs (archive
  unreachable); do NOT rely on apt here.
- Chromium's libEGL (`/opt/meta-chromium/libEGL.so`) is NOT a substitute: it lacks
  `eglGetCurrentDisplay` and Blender still aborts (exit 134) with LD_LIBRARY_PATH set.
- The sibling job runs fine WITHOUT any EGL shim because its script sets
  `scene.cycles.device = 'CPU'`. Spooki's render_idle.py did NOT set a device (GPU
  default -> EGL abort). Fix applied to the resume script only (no run yet):
  `spooki/render_idle_resume.py` now sets `sc.cycles.device='CPU'`, frames 10-31.
  Use device='CPU' in every render/export script in this job (proof.py already does).

## Spooki motion — NOT DONE (do not claim it)
- Present: idle_frames/f_0001.png .. f_0009.png (720x720, Cycles 32 samples, denoising).
- Missing: f_0010 .. f_0031. Next step when Blender is free, in order:
  1. `blender -b --python ~/workspace/all-models-fix/spooki/render_idle_resume.py`
     (no LD_LIBRARY_PATH shim; CPU device; resumes frames 10-31 only)
  2. `ffmpeg -y -framerate 24 -i idle_frames/f_%04d.png -c:v libx264 -pix_fmt yuv420p spooki_motion.mp4`
  3. `ffprobe` frame count = 31; verify loop closes (frame 31 = frame 1 pose values —
     make_idle.py keys frame 31 = frame 1 values by construction, t=2*pi).
  4. Only then update spooki/FIX-REPORT.md + ALL-MODELS-FIX-REPORT.md to mark motion DONE.
- Spooki texture fix itself remains DONE/staged from the previous agent:
  spooki_fixed_idle.glb 15,234,992 B, SHA-256 390075fcb888b0d87aba2bd3b08dc980c81ec420722947fb68a1757f145e8211
  (re-verified this run with verify_glb.py: 11 meshes, 24 images, skin Armature 284,
  1 animation AUTHORED_idle_spooki).

## Items a-e — NOT exported yet (same Blender-window blocker, in task order)
Working copies made (byte copies of originals, originals untouched) and ready:
- astra/astra_work.blend (13,839,497 B, md5 4083d02147a30a01d188eb1df18214f7 = original copy)
- kiriko/kiriko_work.blend (28,463,254 B, from real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend)
- qhala/qhala_work.blend (121,144,763 B, from missing-favorites-work/qhala/qhala_FIXED.blend)
- jessy/jessy_work.blend (27,588,506 B)
- milking/milking_work.blend (37,834,254 B, v1.03)
Scripts ready (no Blender run yet): inspect.py, export_glb.py (no shapekey clearing,
unhides mesh/armature, keeps original actions — foreign Astra TOBI clip drops automatically
because the source is the original), proof.py (Cycles CPU, denoising ON, 128 samples,
bright world, front + 3/4, bounds-based framing), verify_glb.py (GLB JSON parse).
Run order per item: inspect -> repair in working copy only -> export_glb.py ->
verify_glb.py -> proof.py (Astra also: short motion; see below) -> FIX-REPORT.md +
staged data-patch.json -> master report update. No pushes.

## Findings to use at run time (from file inspection, NOT Blender — verify in Blender)
- Qhala: qhala_phone_fixed.glb AND qhala_phone_complete.glb both show Cube 0 targets,
  Cube.002 0 targets, Tiny Eye 0 targets (body 34, head 36, feet-claws 1 present).
  bone_map.py in qhala-complete-100 says the OLD phone script CLEARED shapekeys
  (old GLB had 6/38/13 targets for brows/lashes/eyes) — export_glb.py does no clearing,
  but the complete GLB still shows 0, so inspect Cube/Cube.002/Tiny Eye shapekey counts,
  modifiers and hide_render in qhala_work.blend before exporting; if keys exist in the
  blend but export drops them, try export_apply=False as a diagnostic, and record the
  exact cause — do not fake targets.
- Qhala AUTHORED animations in qhala_phone_complete.glb: v01 (4396 channels, armature),
  lash_shapekeys (1 channel -> node 'qhala_eyelashes', weights),
  head_shapekeys (1 channel -> node 'qhala_head', weights). There is NO pre-existing
  weights channel targeting Cube (brows) or Tiny Eye in that GLB — record that honestly;
  the fix makes the lash channel drive real Cube.002 targets (node qhala_eyelashes) and
  preserves brow/Tiny-Eye targets for use; do not invent brow/Tiny-Eye channels.
  AUTHORED actions originate in qhala-complete-100 (pass2_motion.py renames
  qhala_rigAction / cobra_girl_head / Cube.002 actions); qhala_FIXED may not contain
  them — if absent, pull the actions from qhala-complete-100/qhala_COMPLETE.blend or
  qhala_pass2_work.blend into the WORKING copy only, and record the source file.
- Kiriko: fix the meshopt phone GLB's content profile (4 meshes -> +Mask +PS Panty Mesh,
  EyeMoisture-4 texture Kiriko_Eyes_B); meshopt compression in Blender's exporter is
  optional — if unavailable, ship standard GLB with the same content and say so.
- Astra life: original actions are single-frame/PoseLib only. A short motion may be an
  AUTHORED gentle idle (Spooki pattern: root bob + torso/chest sway, guarded by bone
  existence) labelled AUTHORED; otherwise record NEEDS-RETARGET and do not fake an
  action count. The staged GLB keeps the original single-frame/PoseLib actions only,
  minus the foreign TOBI clip.
- Jessy: restore CondensationNormal.jpg + seamless-human-skin-normal-map as normal
  textures (inspect how the original wires them; the old GLB kept only a combined
  Condensation_Roughness_Mix + fabric normal).
- Milking: restore Handle image (Grip Rubber, White plastic) + Wheel image (Material.001).

## Still blocked (unchanged, re-recorded per task)
- Adri (355 MB) + Lae'zel (675 MB): quiet-window jobs, NOT attempted.
- Pond: separate boots job, fixed-staged there, NOT duplicated here.
- 10 SmutBase environments: URLs not recovered, 0 files on disk — parent/browser job
  needed; never substituted. No guessed URLs, no commercial-game files, no pushes.

## REVISED TARGETS 2026-11-04 (Jay's full-bones/skin/texture rule — read FULL-BONES-SKIN-TEXTURE-AUDIT.md + REEXPORT-LIST.md)
No export has been done under the old targets, so no rework is wasted. Do NOT land anything; staged only, proof per model as before. These targets REPLACE the narrower ones in the earlier sections for the same items:
- Kiriko: skins Kiriko 246 + Kiriko_RIGIFY 624 = 870 total (second skin beside main).
  Mask = rigid accessory in original (no armature modifier per audit — NOT a skin loss, but
  the mesh must be present). PS Panty Mesh = armature-skinned (596 verts, 268 shapekeys).
  EyeMoisture-4 -> Kiriko_Eyes_B. Images: 74 original vs 14 staged — recover the EXACT
  variant names from the original (Blender inspect) before export; the audit states the
  exact variant names are UNVERIFIED (tattoo/overlay/HDR variants not mapped), so do NOT
  guess them. Export from the original with materials EXPORT and compare the GLB image
  list against the original's MATERIAL-REFERENCED image list; record referenced-vs-total
  honestly (unused/env/HDR images are exclusions, not drops). Meshopt twin is judged on
  the full-textured twin for weights (meshopt BIN is unreadable by a plain parser) — the
  re-export should be in a non-meshopt form so JOINTS/WEIGHTS can be verified, or verify
  weights via the full twin and say which file was weight-checked.
- Qhala: bones + skin already PASS (1463+774). Restore body_glow.png, head_glow.png,
  head_eyemask.png (not just *_glowTrim). Re-export at ORIGINAL 4096 px (phone GLB is
  2048 px — size flag, separate from the missing-image fault). GLB JSON does not record
  pixel size reliably: verify sizes by extracting embedded images from the GLB and
  reading pixel dimensions with PIL. Primary source remains qhala_FIXED.blend (the fixed
  master) unless its texture sizes are found reduced, in which case fall back to
  Qhala_Upgrade_Version_1.1.blend (117,072,476 B) and record the switch + which fixes
  were re-applied. Morph targets (Cube 7 / Cube.002 40 / Tiny Eye 15) and AUTHORED
  animation channels are still required as in the earlier plan.
- Jessy: bones PASS (526 staged +1 root + 104). The 2-normal-map fix stands (they are
  normal maps, not diffuse drops — the audit marks Jessy PASS on texture). Export must
  contain BOTH skins (Rig.BloodySussy + Rig.Base.BloodySussy); verify in GLB JSON and
  record both counts — no rig dropped.
- Astra: skins Armature_Astra 1099 + Carbine S0 15 + metarig 299 = 1413 total. All 45
  original images (body materials Torso-4/Face-3/Legs-3/Arms-3/Genitalia-1 textured, not
  clay). Full mesh set: Astra_Hair, Astra_Shoes, Astra_Shirt, Astra_Pants, Astra_Vest,
  Astra_Hood, Astra_Glove, Astra_Bracelet, Astra_Earrings, Astra_Equipment (+ Eyes/
  Eyelashes/MouthParts per earlier plan). Drop the foreign TOBI clip (automatic when
  exporting from the original only).
- Milking: bones PASS (37 original, 38 staged +1 root). Restore Handle (Grip Rubber,
  White plastic) + Wheel (Material.001). Skin check: BezierCurve tubes + Plane.002
  (18,314 rigid verts in staged GLB) — weight them OR prove bone-parenting from the
  original (parent type / armature modifier per object in the original inspect). A
  bone-parented tube is original-faithful rigid, not a loss; record which it is per mesh.
- Spooki fixed file: PASS* except the eye flag. Before calling Spooki fully skinned:
  inspect Spooki.blend Eye.L/R (80 verts each, rigid in spooki_fixed_idle.glb) — check
  parent type, armature modifier, and vertex groups. If the original WEIGHTS the eyes,
  weight them to Armature 284 in the working copy and re-export the fixed GLB (then
  re-verify: 0 zero-weight verts, eyes carry JOINTS/WEIGHTS). If the original
  bone-parents the eyes (or leaves them unweighted), record that as original-faithful
  rigid, not a loss — do not invent weights. This check is a separate Blender inspect
  AFTER the motion render (one Blender job at a time); it does not change the idle frames.
- SECONDARY-RIG MECHANICS (inspect before claiming, for Kiriko_RIGIFY / Astra metarig /
  Carbine S0): a glTF skin exists only where a mesh carries that armature's weights.
  At inspect time, record per armature: which meshes have an armature modifier pointing
  to it, and whether it deforms anything. If a secondary rig deforms NO mesh in the
  original, a faithful export cannot invent a skin for it — record that exactly and do
  NOT fake a skin; report the rig's node presence (or absence) in the GLB JSON and let
  the parent decide. If it does deform meshes, the unhide-all export must carry it and
  the GLB skins list must show both counts.
- NOT in this queue (per REEXPORT-LIST, do not expand scope): Adri + Lae'zel (still
  quiet-window, LARGE-LOAD), Daldri/Conduit/GoldenThumbs/Studio/WH rows (separate jobs),
  PASS rows (Rahkasa, Build-A-Bod, Wolf pair, YeahGal/YeahBoy, HTST, OWTBP, Speculum,
  Fusta, Cum Geometry, candycorn, AnalHook), UNVERIFIED rows (Melanie, Kasumi, Chun-li,
  Town square lot, WH Megami/Chatur — no re-export on a count drop alone).

## UPDATE 2026-11-04 ~17:00 UTC — Spooki motion DONE, Spooki eyes RESOLVED, Astra partial
- Spooki motion DONE: spooki_motion.mp4 (31 frames, 24 fps, 720x720, SHA e00e0bfa…).
  Loop verified closed (f31 vs f1 mean 0.0099/255). Root cause of the post-restart
  EGL abort found by bisection: the EMPTY grease-pencil object
  Retopo_Mesh.005_SurfaceDrawing (1 layer, 0 frames, 0 strokes) forces a GPU/EGL
  context at Cycles render start; render_idle_resume.py now sets CPU device AND
  hides GREASEPENCIL objects in-memory only (blend on disk untouched).
- Spooki eyes RESOLVED (no re-export): original eyes are bone-parented to spine.004
  with no armature modifier; the fixed GLB preserves that parenting (eye nodes
  parented to joint node spine.004). Original-faithful rigid, not a skin loss;
  no weights invented. Spooki is DONE on texture + motion + rig-faithfulness.
- Astra PARTIAL (staged, NOT landed): astra_fixed.glb 30,316,956 B, SHA d18f015a…,
  23 meshes, skins 1099+15+299=1413, 4 animations (3 original + AUTHORED_idle_astra),
  body targets 241, proof stills + 31-frame idle motion verified (loop closes, peak
  moves 7.2% of pixels). TEXTURES BLOCKED: 45 texture files missing on disk (see
  astra/FIX-REPORT.md). Do NOT land Astra as fixed until textures are recovered.
- SIGTERM note: the Astra idle render (31 frames) was SIGTERM-killed at frame 23
  after ~29.5 min by the runtime, not by this job and not by a Blender error;
  frames 24-31 were resumed cleanly. Long single renders should be chunked
  (≤ ~25 min per background Blender run) to survive this.
- Still queued, in order: Kiriko, Qhala, Jessy, Milking (scripts + working copies ready).
