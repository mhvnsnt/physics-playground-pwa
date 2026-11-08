# After Adri: Kiriko sign check, then Qhala — working notes (2026-11-05)

Order fixed by parent task: Adri video FIRST, then Kiriko, then Qhala.
This file is notes only; the videos themselves are the deliverables.

## Kiriko sign check (BEFORE any Kiriko full render)
Applied blend: kiriko/kiriko_face.blend (28 MB, frames 1-457, from
bare-base-work/kiriko/kiriko_bare.blend, SultryRenders ORIGINAL — NOT curvy).
Driver: apply_face_bones.py drives the RIGIFY armature only
(object with "RIGIFY" in name). DEF bones are NOT keyed directly —
they carry COPY_TRANSFORMS from Kiriko_RIGIFY. Verify this holds in
the test stills (face must move; if frozen, the Rigify->DEF chain
is the suspect, not the timeline).

Signs to verify VISUALLY on test stills 1, 140, 368, 444 (scene frames):
- Jaw: script sets lowerJaw rot X = -jawOpen*0.7. Parent task states
  jaw open = +X rotation. These disagree in sign. At scene 368
  (jawOpen smoothed 0.849) the script sets -0.594 rad. View 368 vs 1:
  if the mouth reads CLOSED at 368, the script sign is flipped —
  flip to +0.7, re-apply from kiriko_bare.blend to a NEW working
  copy, re-test 368 only. Do NOT commit to a full render on a
  flipped jaw.
- Eyes: script eye.L rot Z = +(out-in)*0.4, eye.R = -(out-in)*0.4;
  pitch rot X = -pitch*0.3. At scene 140 (glance region, jaw 0.602)
  and scene 139, check gaze direction against the timeline
  (eyeLookOutLeft 0.956 + eyeLookInRight 0.953 at timeline 138 =
  leftward gaze). If gaze reads mirrored, flip yaw signs.
- Eyelids: eyelidUpper rot X = +blink*0.6, eyelidLower = -blink*0.3.
  At scene 144 (blinkL peak 0.774) the LEFT eye must read closed.
  Blinks come from tracked eyeBlinkLeft/Right only — no invented timing.
- Lips: script lipCorner location X (L +pucker*0.012 - smile*0.010,
  R mirrored), Z smile*0.008; lipUpper/LowerMiddle location Y
  -pucker*0.010; lipLowerMiddle Z -jaw*0.010. Parent task states
  lip-corner +Y = inward — the script uses X for inward/outward.
  At scene 444 (pucker 0.984, sustained end pout) check corners
  actually pull inward; if they slide sideways or push forward
  instead, the corner axis is wrong and must be re-probed
  (move corner +Y small, measure mesh) before re-applying.
- Tongue: NO keys in the script, by design — timeline has no tongue
  channel. Parent's tongue note (local +Y forward; first probe drove
  tongue 0.77 m backward into the throat) matters only if tongue
  were driven; it is not. Tongue stays still in Kiriko's video.
  State that on the video note; never fake it.
- Unmapped for Kiriko (NOT faked): jawForward/Left/Right,
  mouthStretch, mouthFunnel, mouthPress/Roll/Shrug/Dimple,
  cheekSquint, noseSneer, mouthLeft/Right detail, cheekPuff
  (no direct cheek bones driven).

Render for the test (sibling-proven style, existing camera, no
world/light creation unless the frame proves it is needed):
object "Kiriko Mesh", frames 1,140,368,444, bright plain background,
Cycles, textured. Then full video = every 3rd scene frame (153),
24 fps, same as Adri.

## Qhala (after Kiriko)
Applied blend: qhala/qhala_face.blend (114 MB, frames 1-457, mapped
16/16, object "qhala_head"). Mapping: browInnerUp/browOuterUp ->
"eyebrow up"; browDown -> "eyebrow down"; eyeBlink -> "blink";
eyeWide -> "eyes open"; mouthSmile -> "smile";
mouthSmile+jawOpen -> "smile open"; mouthPucker -> "pucker";
jawOpen -> "lips part"; cheekPuff -> "cheeks puff";
mouthFrown -> "frown".
PLAIN LIMIT: NO eye-gaze keys exist on qhala_head — her video will
NOT show eye rolls/glances as eye movement. State that plainly on
the video note; NEVER fake gaze with head movement.
Tongue: no tongue keys on qhala_head — still by design.
Unmapped (not faked): eyeLook all, jawForward/Left/Right,
mouthStretch, mouthFunnel, mouthPress/Roll/Shrug/Dimple,
cheekSquint, noseSneer, mouthLeft/Right detail.
Test stills first (1,140,368,444), then full video every 3rd frame.

## Render rules carried over from the Adri pass
- ONE Blender at a time; check pgrep -x AND my own PID before
  starting; never start a second Blender while a sibling runs.
- Detached (nohup) launches only — the exec tool kills foreground
  renders at ~180-310 s.
- Plain environment for Cycles (sibling-proven): NO
  LD_LIBRARY_PATH EGL shim. The video-mocap/lib/libEGL.so.1 shim
  gave EGL_BAD_PARAMETER + segfault; no shim gives
  "Couldn't open libEGL.so.1" + abort 134 IF the script creates
  cameras/lights or edits world nodes. The sibling-proven script
  (existing camera, engine/samples/denoise only) renders Cycles
  with no libEGL at all. So: use existing cameras, no world/light
  creation, unless a viewed frame proves a change is needed —
  and then test that change on ONE frame first.
- The mesa symlink fix in AGENTS.md is currently BROKEN:
  video-mocap/lib/egl/libEGL.so.1 dangles
  (/lib/x86_64-linux-gnu/libEGL_mesa.so.0 does not exist).
  Do not rely on it until the system mesa EGL is restored.
- Chunk renders, resume by frame-file existence, assemble with
  ffmpeg glob order at 24 fps. View jaw/pucker/glance frames
  before claiming any video done.
