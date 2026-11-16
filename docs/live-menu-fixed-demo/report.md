# Live Menu demo — fixed (Part B)

Private personal use only. No new downloads, no live browser, no repo push from this task.
All panels/frames below are real renders from the files on disk — nothing is faked,
no clay is labelled textured, no character's render is used for another character.

## Deliverables

- Screenshot: `live-menu-fixed.png` (1080 px wide phone screen)
- Motion video: `live-menu-fixed-motion.mp4` (720×720, 6.1 s, 61 frames @ 10 fps, H.264)
- This report: `report.md`

## Per character

### Kiriko — TEXTURED, moving, NOT T-pose
- Source used: `~/workspace/kiriko-phone-local/kiriko_phone_textured.glb`
  (39,333,284 B, 29 materials, 30 textures) for the motion frames, via the existing
  rendered sequence `~/workspace/fullbody-demos/kiriko/frame_*.png`.
- Textured: YES (green hair, topknot, white bow, eyes/lashes on in the frames).
- Pose in screenshot: Pose B mid-motion — one arm raised, opposite leg stepping,
  head turned. Not a T-pose.
- Clip source: AUTHORED_LIFE (hand-built pose keyframes, same action as the existing
  `kiriko_pass2_motion.mp4`, 3.1 s, 480×480). Label in video/screenshot: AUTHORED.
- Render settings (original sequence): Blender 5.2, Cycles, CPU, 8 samples, 480×480.
- Note: the first-showcase T-pose still exists separately as
  `kiriko_pass1_fullblend.png` (1080×1080, textured, eyes on) — that is the allowed
  first showcase only. The fixed menu itself shows motion frames.

### Jessy 2.0 — TEXTURED, moving, NOT T-pose
- Source used: original blend
  `~/workspace/browser_downloads/sess-3768164200/browser-download-20261102T210359.398904204Z-0-Jessy_v2.blend`
  (27,588,506 B). The phone GLB `~/workspace/all-models-work/phone-glbs/jessy_phone.glb`
  (15,701,368 B, 7 packed images) was tried first and REJECTED for posing: its Rigify
  FK bones do not move the mesh (IK/FK switch baked to IK), and direct torso rotation
  tore the clothing. The original blend poses cleanly, so the blend is the source for
  all new Jessy frames.
- Textured: YES — skin texture, red bra top, blue jeans, brown hair, red eyes, smile.
  Verified visually in every new frame. (Phone GLB inspect: 10 meshes, 2 armatures
  Rig.BloodySussy 526 bones, 7 packed images, 17 texture nodes.)
- Pose in screenshot: Pose B wave — her left arm raised, head turned, torso leaning.
  Pose C (mirror wave, right arm raised) is frame `jessy_04.png` in the sequence.
- Clip source: AUTHORED (new, built for this fix) — 7 frames interpolating
  relaxed → wave → mirror wave → relaxed, rendered from the blend. Label: AUTHORED.
- Render settings: Blender 5.2, Cycles, CPU, 8 samples, 480×480, blend's own camera,
  lights and purple vignette world. Frames: `work/jessy_seq/jessy_00.png` … `jessy_06.png`.
- Existing textured Pass 1 `~/workspace/fullbody-demos/jessy/jessy_pass1.png`
  (1080×1080, T-pose) is the allowed first showcase only and is NOT used in the
  fixed menu screenshot.

### Lae'zel — TEXTURED FRAME (see honest limit) + CLAY motion clip (labelled)
- Source used: original blend extracted from
  `~/workspace/browser_downloads/sess-3981013177/browser-download-20261102T223055.904083983Z-0-Laezel.zip`
  (340.65 MB zip, single file `Lae'zel.blend`, 675,653,991 B on disk / 645 MB extracted).
  This is the FEMALE default file from that zip. The separate FUTA switch file was
  NOT part of this task's source list and was NOT used here.
- Phone GLB `~/workspace/real-model-demo-v2/laezel_real.glb` (4.6 MB) is CLAY
  (0 textures) — it is NOT presented as textured anywhere.
- Textured: YES — single frame `work/laezel_textured.png` (copied from
  `work/laezel_textured_fill.png`). Skin tones, shading, braided hair, pointed ears
  and red face texture are all visible; it is not grey clay. Delivered frame is a
  rest/A-pose showcase frame, NOT a motion frame — motion for Lae'zel in this fix
  remains the clay clip below, labelled as such.
- Pose: rest/A-pose (arms angled down/out), author's pose from the original blend.
  This is the single textured showcase frame for Lae'zel; it is not presented as
  a motion pose.
- Clip source: motion video segment is the REAL clip already on disk,
  `~/workspace/fullbody-demos/laezel/laezel_pass2_realclip.mp4` (3.2 s, 480×480,
  16 frames, REAL clip 1–501). In the fixed video it is burned-in labelled
  "CLAY phone copy — REAL clip" in amber, and the screenshot footer says plainly
  that the motion clip is the clay phone copy. The labels are never mixed:
  textured frame ≠ clay clip.
- Render settings (delivered frame): Blender 5.2, Cycles, CPU, 8 samples, 480×480,
  author's Camera 1 + 5 lights + one added front area fill light (energy 800, at
  the camera) so the skin texture reads instead of rendering near-black; the
  frame is otherwise the original blend's meshes, materials, textures, rig and pose.
  Textures were downscaled to 1024 px in a working copy for RAM only
  (`work/laezel_full_ready.blend`, 242 MB, 74 images after unused-image removal);
  the original 645 MB blend on disk was NOT modified.
- Why it was hard: the original blend carries 119 images (74 used by all meshes'
  materials, including 8192 px UDIM sets), a 417-bone rig with 29 dependency
  cycles and Python morph drivers that fail in background mode, and several sibling
  Blender jobs were running at the same time. Six Cycles attempts were killed
  (exit 137, out of memory) at render start before the fix below. See
  "Lae'zel render attempts".

### Qhala — TEXTURED, replaces the old "No model yet" card
- Source used (NEW): `~/workspace/browser_downloads/sess-730209713/browser-download-20261103T155142.223669264Z-0-Qhala_Upgrade_Version_1.1_XiMddxB.blend`
  (117,072,476 B).
- Inspect (headless, Blender 5.2): 426 meshes total, of which 8 are the character
  (`qhala_body` 15,439 verts, `qhala_head` 7,709, hand/foot claws, eyebrows,
  eyelashes, TinyEye, tongue); the rest are rig-widget shapes. Armatures:
  `qhala_rig` 1,463 bones, `cobra_girl_metarig` 774 bones. Images: 14, ALL packed
  (body/head/mouth BaseColor + Normal + glow/glowTrim, nails, garden HDR).
  13 texture nodes. Shape keys: body 35 (thicc, hips big, thighs big, boobs big1/2,
  tail thickness, …), head 37 (smile, grin, blink, eyebrow up/down/angry, …).
- Textured: YES — rendered frame shows dark glitter skin, neon green glow trim,
  magenta chest, garden HDR backdrop. This is a real render from the new file.
- Pose: Pass 1 first showcase, rest pose (arms out). T-pose is allowed ONLY as the
  very first showcase with texture/eyes on — this is that frame, and it is labelled
  "Pass 1 first showcase". No motion clip for Qhala is claimed in this fix.
- Render settings: Blender 5.2, Cycles, CPU, 32 samples (a cleaner re-render of the
  8-sample frame), 480×480, fitted camera, sun light, grey world (garden HDR comes
  from the file's own packed world texture). Frame: `work/qhala_pass1_32.png`.
  Widget shapes hidden from render.

## Video contents (live-menu-fixed-motion.mp4, 61 frames @ 10 fps)

1. Kiriko — TEXTURED — AUTHORED (31 frames, existing authored sequence)
2. Jessy 2.0 — TEXTURED — AUTHORED (7 new blend frames, looped ×2 = 14 frames)
3. Lae'zel — CLAY phone copy — REAL clip (16 frames, existing real-clip sequence,
   amber label — never called textured)

No stills, no screenshots of a T-pose page. Every segment is rendered frames that move.

## Lae'zel render attempts (all on this VM, Blender 5.2.0)

1. Full original blend, Cycles 8 samples, 480×480, author's camera — killed (137).
2. Same + Simplify texture limit 1024 — killed (137).
3. Same + all 88 images over 1024 px downscaled in memory — killed (137).
4. Working copy with extra rigs, hidden clothing and `*.Shape` objects removed,
   orphans purged, images scaled — killed (137).
5. Stripped copy (`laezel_stripped.blend`: only body, hair, accessories, eye
   moisture, Camera 1, 5 lights; armature modifiers, shape keys and drivers removed;
   meshes/materials/textures kept), images scaled — killed (137).
6. Stripped copy + unused images removed first (108 → 63 used), then used images
   scaled to 1024 px, then Cycles render — killed (137) at render start while
   sibling Blender jobs were also running (VM free RAM ~1.3 GB at that moment).
7. Root cause found: `image.scale()` alone did NOT shrink the saved file — the
   already-packed images re-saved at full size (reloaded MAXIMG still 8192),
   because the scaled pixels were never re-packed. Fix: scale, then `image.pack()`
   unconditionally, then save. Baked copy dropped 487 MB → 143 MB, MAXIMG 1024.
8. Stripped copy rendered from the baked file — SUCCEEDED as Cycles 8 samples,
   but the hair mesh had collapsed (Hair Rig removed, hair stored offset), so
   that frame was rejected as a showcase (hair blob by the leg, no hair on head).
9. FINAL, DELIVERED: same bake applied to the FULL original blend (rigs, drivers,
   pose, lights, camera all kept; only unused images dropped, 119 → 74, and used
   textures scaled to 1024 px + re-packed; `work/laezel_full_ready.blend`),
   Cycles 8 samples, 480×480, author's Camera 1 — SUCCEEDED
   (`work/laezel_textured_full.png`), then one more render with a front fill light
   for readability — DELIVERED as `work/laezel_textured.png`.
   The stripped hair-collapsed frame is kept only as a rejected intermediate and
   is NOT used in any deliverable.

## Honest limits

- Lae'zel motion in this fix is clay, full stop. Her textured item here is ONE
  still frame from her original blend (`work/laezel_textured.png`, rest/A-pose,
  fill-lit, textures downscaled to 1024 px for RAM). That frame is never called
  motion, and the clay motion clip is never called textured.
- Qhala has no motion clip in this fix (Pass 1 still only). Her rig has 1,463 bones
  and no baked actions, so motion would be AUTHORED only — not claimed here.
- Kiriko's screenshot panel is a crop of a rendered motion frame (framing only,
  no texture or pose change). Jessy's panels are direct renders, uncropped except
  for panel fitting in the composer.
- No files were pushed to any repo from this task. The parent pushes.
- FUTA mode for Lae'zel was not wired here: it needs the separate
  `Laezel_FUTA.zip` / `Lae'zel FUTA.blend` file, which was not in this task's
  source list. Route that as its own task if wanted.
