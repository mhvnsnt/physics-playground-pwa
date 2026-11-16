# Spooki — FIXED from original (staged, NOT landed)

- Original: `browser_downloads/sess-1454347494/browser-download-20261103T011127.924078371Z-13-Spooki_-_Public_Release.zip` (9,289,900 B)
  → extracted `Spooki.blend` (12,491,752 B), title "Spooki The Busty Ghost Aunt [Hyper Breast Model] (GuacamoleMuffler OC)",
  SmutBase https://smutba.se/project/b6a58440-7b80-4c28-9cff-7b510cb5c19d (licence not recovered — not guessed).
- Old phone GLB: `all-models-work/phone-glbs/spooki_phone.glb`, 2,706,916 B, 11 meshes, 1 image, 0 animations.
  Defect: exactly 1 shared image as metallicRoughnessTexture on every material, NO base-colour texture anywhere;
  materials Eye, VertexPaint, Sweater untextured.
- Fix: re-exported from the ORIGINAL blend (working copy `spooki_work.blend`, original zip untouched),
  Blender 5.2 glTF exporter, materials EXPORT, image format AUTO, textures at original size (no downscale).
- Fixed GLB (texture fix): `spooki_fixed.glb`, 15,043,360 B.
- Fixed GLB (texture fix + AUTHORED idle): `spooki_fixed_idle.glb`, 15,234,992 B,
  SHA-256 390075fcb888b0d87aba2bd3b08dc980c81ec420722947fb68a1757f145e8211.
  This is the staged file to land (replaces the 2,706,916 B landed file).
  Verified by GLB JSON parse: 11 meshes (same 11: Body, Eye.L/R, Brows, Flame, Hair, Lashes, Panties,
  Shirt, Sweater, Teeth), 24 images, 10 materials, 1 skin (Armature, 284 joints — exact match to original),
  0 animations (0 original actions — NO-ACTIONS, honestly, not faked).
  Base-colour textures now per part: Body→Spooki-Body diffuse, Eye→Spooki_Eyes, Brow→Brows diffuse,
  Hair_Flame→Flame diffuse, Hair→Hair diffuse, Lashes→Lashes diffuse, Panties→Panties diffuse,
  Sweater→Fabric019_2K_Color (the original Sweater material's own colour source; its baked diffuse
  node is not wired in the original material), Teeth→Teeth diffuse.
  VertexPaint remains untextured — matches the original (no images on that material), not a defect.
- Proof: `proof_front.png` (Cycles, denoising ON, 128 samples, bright plain background,
  720×720, 3/4 view — Spooki's arms reach forward along Y, so a straight -Y camera looks
  down her arms; the 3/4 angle is the honest showcase angle. Her scale is ~20 units tall;
  full-body framing needs camera distance ~65; pale white skin needs a mid-grey plain
  background or it washes out — both lessons recorded for other pale models).
  Motion: DONE — `spooki_motion.mp4`, 21,591 B, SHA-256
  e00e0bfa401e82e803d22ddebf3b0a74256ed43e3c6ac05a0eda619220878d47,
  encoded 2026-11-04 from all 31 `idle_frames/` PNGs (720×720, Cycles 32 samples,
  denoising ON, fixed 3/4 camera, AUTHORED_idle_spooki action) at 24 fps.
  Verified: ffprobe nb_frames=31, 720×720, duration 1.291667 s (31/24).
  Loop closes: source PNG f_0031 vs f_0001 mean abs diff 0.0099/255, max 1 level,
  97.07% pixels identical (denoising noise only — frame 31 keys frame-1 values by
  construction); motion is real, not a still: f_0008 (bob peak) vs f_0001 changes
  6.95% of pixels, f_0023 (trough) 9.45%. Frames 1–9 rendered pre-restart; frames
  10–31 resumed after the sibling Blender window freed, with the empty grease-pencil
  annotation hidden in-memory only (see render note below) — the .blend on disk was
  not modified. The earlier camera-orbit frames in `frames/` are superseded by the
  idle motion and are NOT the proof motion.
  Render note (2026-11-04): post-restart Blender aborts at Cycles render start with
  `Couldn't open libEGL.so.1` (system libEGL was wiped by the VM restart; Chromium's
  libEGL lacks `eglGetCurrentDisplay` and is not a substitute). Root cause found by
  bisection: the empty grease-pencil object `Retopo_Mesh.005_SurfaceDrawing`
  (1 layer, 0 frames, 0 strokes) forces a GPU/EGL context at render start.
  `render_idle_resume.py` sets `cycles.device='CPU'` AND hides GREASEPENCIL objects
  in-memory only; with that, frames 10–31 rendered cleanly (exit 0, IDLE MOTION DONE).
- Life/upgrades: none from the original (0 actions). Next step if Jay wants motion: authored idle
  or open-licensed retarget — NOT claimed here.
- Eye-skin check (2026-11-04, revised full-bones rule — RESOLVED, no re-export needed):
  Original Spooki.blend Eye.L/R (80 verts each) have NO armature modifier (only UVProject);
  they are bone-parented to Armature bone spine.004 (parent_type=BONE). The fixed GLB
  preserves exactly that: Eye.L/R nodes 234/235, no skin, parented to node 236 spine.004,
  which IS a joint in the Armature 284 skin — so the eyes follow the rig in the GLB
  exactly as in the original. Their vertex-group entries (non-zero weights for face
  groups like c_eye.l, eyelid groups) do not deform anything without an armature
  modifier and are leftover groups, not an armature skinning. Verdict: rigid-as-
  bone-parented is ORIGINAL-FAITHFUL, not a skin loss; no weights were invented and
  no re-export was made. Spooki fixed file may now be called fully rigged-faithful:
  98,656/98,816 verts skinned with 0 zero-weight verts + 160 eye verts bone-parented
  to spine.004 (per the full-bones audit's own PASS* accounting).
- Data/bio patch: none applied to live models.json (parent applies only after the GLB lands).
  Staged dest (proposed): `examples/spooki/Spooki.glb` (replaces the landed clay-ish 2,706,916 B file).
