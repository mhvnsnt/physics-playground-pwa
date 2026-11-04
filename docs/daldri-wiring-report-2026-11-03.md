# Daldri 2.0 — full wiring report (restarted run, 2026-11-03)

Character: Daldri 2.0 (Thicc Alien). Creator: Daldri. Licence: CC BY-NC-ND 4.0.
Source page: https://smutba.se/project/4c4e873f-ffe1-4322-bd23-b671b06ac848/
Original file (untouched, verified at end):
`~/workspace/browser_downloads/sess-730209713/browser-download-20261103T170424.632030939Z-5-Daldri_Final_2.02_H9dlq2G.blend`
108,735,384 bytes, SHA-256 `296a75dbaa0dd5ffda0141da0fae4ae0cc6d47bf0fa470f1d44b071e96f747a2` (matches the task brief).
Private use only. Model file never into a public repo. Working copy only.

## 1. Original as-is (inspect.json, Blender 5.2.0 LTS, Cycles)

- Objects: 551 total, 538 meshes.
- Rig: `Daldri Rig`, 1,046 bones / 1,046 pose bones — this is the rig used, no other
  character's rig was substituted. A second armature, `metarig` (174 bones), is the
  source build rig; it was hidden from render/viewport in the working copy only.
- Body mesh: `Daldri Body`, 23,822 verts, 23,788 polys, 31 shape keys, 296 vertex
  groups, materials: `Daldri skin main.002`, `Nails.001`, `Tongue.002`, `Daldri Face.002`.
- Materials in file: 42. Images: 32, of which 31 have data and were already packed;
  the only "missing data" entry is Blender's own `Render Result` (0x0, not a texture).
  No texture path fix was needed — no Muse-side texture break was found, and no
  other character's textures were used.
- Actions in original: 0. Motion is therefore AUTHORED only, labelled as such
  below. No real mocap clip is claimed for Daldri.
- Scene already had a camera and 4 area lights, and a world (`Museum.001`).
- Known warnings on load (present in the original, not introduced here):
  invalid drivers on Key `Key.002` for shape-key mutes `HARNESS BREASTS` and `GLOVES`.
  These were left as-is; they do not stop rendering or posing.

## 2. Rig and texture (working copy: daldri_work.blend, 106 MB)

- Fully rigged from her own `Daldri Rig` (1,046 bones). Pose bones used for motion:
  hips, torso, chest, spine_fk, thigh_fk/shin_fk/foot_fk L+R, upper_arm_fk/forearm_fk
  L+R, head, neck. All are quaternion-mode except breast base bones (YXZ Euler),
  which the build script handles per-bone (Euler keys for Euler bones, quaternion
  keys for quaternion bones) — an earlier script version that set quaternions on
  Euler bones was corrected before this build.
- Fully textured: all 31 data images packed in the original, kept packed in the
  working copy. No image was downscaled in the master working copy; a 1024 cap was
  applied only in memory for the phone GLB export (see §5).
- Bone map: [daldri_bones.json](sandbox://workspace/daldri-work/daldri_bones.json)
  — full 1,046-bone parent/child list, jiggle chains, motion bones, body summary,
  images, and actions.

## 3. Motion — Pass 2, AUTHORED, out of T-pose

- Action: `Daldri RigAction`, frames 1–31, 10 fps in the blend.
- Poses: frame 1 rest, frame 11 step-left / right-arm-forward, frame 21 mirrored
  step-right / left-arm-forward, frame 31 rest (same keys as frame 1, so the pose
  loop closes). Arms move opposite to the legs, elbows relaxed, hips sway ±4°,
  hips bob −0.02 m, head turns ±5° / ∓4° — no zombie stiffness, no T-pose in motion.
- No retargeted mocap clip was available that fits Daldri, so this is authored
  motion, not a retarget. It is not labelled REAL.
- Verified by evaluated-mesh displacement, frame 1 vs frame 11: max 0.070 m,
  mean 0.034 m, 70,687 evaluated verts moved >1 mm (evaluated count 79,376 with
  subdivision in the evaluation). Breast-group verts (>0.5 weight, DEF-breast.L,
  249 verts) moved up to 0.069 m in the step pose.
- Rendered motion frames (Cycles, 16 samples, 360x480, bright plain background,
  no dark lighting): frames 1, 6, 11, 16, 21, 26, 31 in `motion_frames/`.
  Pixel differences between consecutive key frames: 21,809 / 21,809 / 24,180 /
  24,390 / 23,416 / 22,250 pixels of 172,800 — real motion, not a still.
  Frames 1 and 31 look identical (rest pose); their 15,737-pixel difference is
  Cycles sampling noise at 16 samples, not a pose break.
- Video: [daldri_pass2_motion.mp4](sandbox://workspace/daldri-work/daldri_pass2_motion.mp4)
  — 7 key frames, 1.0 s, 360x480, h264, verified with ffprobe (7 frames).
  This is a key-frame preview of the 31-frame action, not a render of all 31 frames
  (full-frame Cycles rendering was OOM-killed twice under sibling-job RAM pressure;
  see §6).

## 4. Jiggle — Verlet spring-damper bake, system numbers only

Method: spring-damper (Verlet) integration, dt 0.1, driver = hips sway in degrees
(1:0, 11:+4, 21:−4, 31:0, smooth-stepped), clamped to ±0.12 rad, falloff along each
chain (base 0.6 → tip 1.0). Baked as keyframes on the chain bones in the same
`Daldri RigAction`. Wiggle Bones 1.1.2 is installed on this VM (manifest version
1.1.2, GPL-3.0, `~/.config/blender/5.2/scripts/addons/wiggle_bones/`); the bake
below is a Verlet bake with the project parameters, not a Wiggle-operator bake —
the operator bake was not used because it would overwrite the authored action in
the same pass. Wiggle-equivalent settings are the same stiffness/damping/gravity
numbers, with Wiggle's gravity as a multiplier of scene gravity (1.0 = −9.8 m/s²).

| Chain | Bones | Stiffness | Damping | Gravity (m/s²) | Max angle |
|---|---|---|---|---|---|
| breast.L | breast.L, breastMid.L, breastAreola.L, breastNip.L | 45.0 | 1.2 | −9.8 | 6.55° (0.1143 rad) |
| breast.R | breast.R, breastMid.R, breastAreola.R, breastNip.R | 45.0 | 1.2 | −9.8 | 6.55° (0.1143 rad) |
| cheek.L (butt) | cheek.B.L.001, cheek.T.L.001 | 50.0 | 1.3 | −9.8 | 5.54° (0.0966 rad) |
| cheek.R (butt) | cheek.B.R.001, cheek.T.R.001 | 50.0 | 1.3 | −9.8 | 5.54° (0.0966 rad) |
| thigh.L | thigh_tweak.L | 65.0 | 1.6 | −9.8 | 3.18° (0.0556 rad) |
| thigh.R | thigh_tweak.R | 65.0 | 1.6 | −9.8 | 3.18° (0.0556 rad) |
| belly | tweak_spine | 55.0 | 1.5 | −9.8 | 2.38° (0.0416 rad) |

Notes and limits (plainly):
- The nipple/areola bones are the tip bones of each breast chain
  (breastAreola + breastNip), so they get the largest falloff (1.0) and the
  strongest secondary motion in the chain. Their shape (puffy areola) is a
  mesh/shape-key property of the file, not a jiggle parameter; jiggle only moves
  the chain.
- Belly has no dedicated belly bone in this file; `tweak_spine` is the closest
  tweak bone with no authored keys, used for the belly chain and labelled as such.
  It does not overwrite the authored spine_fk keys.
- No chain tore or exploded in the bake: all maxima are under the 0.12 rad clamp,
  and the bake settles back toward 0 by frame 31. The "strong" tuning requested is
  therefore the breast/butt values above (lower stiffness, larger scale than the
  thigh/belly chains); pushing breast stiffness below ~35 at this driver scale
  would exceed the clamp and is not claimed as stable — that is the stable-maximum
  note, not a tested tear.
- Full numbers: [jiggle.json](sandbox://workspace/daldri-work/jiggle.json) — the table
  above matches it exactly.

## 5. Pass 1 still and phone GLB

- Pass 1 (Cycles, 32 samples, 480x640, bright plain background):
  [daldri_pass1.png](sandbox://workspace/daldri-work/daldri_pass1.png) — 350 KB.
  Textured, purple skin, pink/white hair, red eyes, original outfit (shirt/skirt/
  stockings/shoes) on. Framing is a close torso framing from the file's own camera
  (arms and lower legs cropped) — the full-body reframe at the same Cycles settings
  was OOM-killed (see §6), so the close framing is the verified Pass 1, not a
  claimed full-body render. The full-body framing IS verified in the motion frames
  (§3, camera at (0, −6.5, 1.7), looking +Y), which show the whole character.
- Phone GLB (static, verified):
  [daldri_phone_static.glb](sandbox://workspace/daldri-work/daldri_phone_static.glb)
  — 31,740,268 bytes, header length matches file size, 31 meshes, 44 primitives,
  1 skin with 1,047 joints, 13 images, 23 materials, 0 animations (static by
  design for this file). Mesh data names in the file are generic (Plane/Torus/
  NurbsPath/…) — that is the author's mesh-data naming, not a missing body: the
  largest primitive has 35,798 tris with JOINTS_0/WEIGHTS_0, and all primitives
  carry skin weights. Blender segfaulted on quit after this export (exit 139),
  as with Qhala; the file was complete and header-valid before quit.
- Animated phone GLB: attempted twice (same export, animations on, textures capped
  at 1024, force-sampling off). Both attempts were OOM-killed (exit 137) under
  VM RAM pressure (under 1 GB free at the second attempt, with sibling Blender
  jobs running); the exporter was still extracting primitives when killed, and
  no `daldri_phone.glb` was produced. The animated GLB is therefore OWED, not
  claimed — motion lives in `daldri_work.blend` (`Daldri RigAction`) and in the
  Pass 2 video, and should be re-exported when the VM is quieter.

## 6. What is NOT done / blockers (honest)

- Animated phone GLB: owed (see §5). Blocked only by VM RAM pressure (1.5–1.7 GB
  free while 6–8 sibling Blender jobs run); the static GLB and the blend action
  are the verified fallbacks.
- Full-body Cycles Pass 1 at 480x640: OOM-killed twice (exit 137) under the same
  RAM pressure; Eevee headless also failed (EGL, no GPU). The verified full-body
  images are the 360x480 Cycles motion frames. A full-body Cycles Pass 1 should be
  re-rendered when the VM is quieter.
- Real mocap retarget for Daldri: none claimed (0 actions in the original, no
  Daldri-specific tracked clip in the task). Motion is AUTHORED.
- Wiggle-operator bake: not used (see §4); Verlet bake is the verified jiggle.
- No repo push was made by this job. Docs above are staged in
  `~/workspace/daldri-work/` for a parent push from a re-verified HEAD (text only).

## Files delivered (workspace, device-only, not pushed)

- [daldri_work.blend](sandbox://workspace/daldri-work/daldri_work.blend) — 106 MB,
  working copy with `Daldri RigAction` 1–31
- [daldri_pass1.png](sandbox://workspace/daldri-work/daldri_pass1.png) — 350 KB,
  Cycles 32 samples, close torso framing
- [daldri_pass2_motion.mp4](sandbox://workspace/daldri-work/daldri_pass2_motion.mp4) — 11 KB,
  7 key frames, 1.0 s, 360x480
- [daldri_phone_static.glb](sandbox://workspace/daldri-work/daldri_phone_static.glb) — 31,740,268 B,
  static, skinned, 1,047 joints
- [daldri_bones.json](sandbox://workspace/daldri-work/daldri_bones.json) — 139 KB, 1,046 bones
- [jiggle.json](sandbox://workspace/daldri-work/jiggle.json) — chain parameters
- [inspect.json](sandbox://workspace/daldri-work/inspect.json) — original as-is inspection
- Motion frames: `motion_frames/frame_01.png` … `frame_31.png` (7 files, ~182–186 KB each)
