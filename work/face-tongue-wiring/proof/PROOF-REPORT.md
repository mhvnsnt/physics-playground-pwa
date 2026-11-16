# Qhala face/tongue wiring — Blender deformation proof

Private only. Nothing pushed to any repo. No original file was modified:
the source is the existing work copy
`~/workspace/all-models-fix/qhala/qhala_work.blend` (116 MB, read only),
and the driven scene was saved as `qhala_face_proof.blend` in this folder.

## What was proved

Qhala's real face rig moves under the recorded 52-value timeline
(`recorded_52_test.json`, SYNTHETIC test data: neutral → wide jaw →
pucker → brow raise → tongueOut ramp → neutral). The mapping's control
bones were driven in Blender 5.2 headless, and the movement was both
**measured on the evaluated meshes** and **seen in Cycles renders**.
Nothing here is faked: every still below is a real render from the
driven proof blend, and every number is a measurement from that blend.

## Drive table (what was driven, and how much)

All amounts were found by deformation probes on this exact rig before
the proof script was written. Pose-bone location is **bone-local**, not
world space — that distinction decided two of the directions below.

| Timeline shape (peak) | Bones driven | Amount at value 1.0 | Probe evidence |
|---|---|---|---|
| jawOpen (0.95) | `jaw`, rotation about local X, positive | 0.65 rad | 0.65 rad → lower-lip mean −10.4 mm Z (down), +13.7 mm Y (back); max vert −62 mm Z. Chin swings down and back, as a hinged jaw should. |
| mouthPucker (0.90) | `lip_corner.l/r` local +Y; `lip_upper/lower_01–05.l/r` local +Y | corners 0.030, segments 0.015 | Full pucker → corner mean inward 29.8 mm, max 41.8 mm. Local +Y on a corner bone is inward (left corner moved −X, right corner +X). |
| browInnerUp (0.85) | `eyebrow_01.l/r`, `eyebrow_lower.L/R` local +Z | 0.050 | All four at 0.06 → brow-region mean +6.1 mm Z, max +46 mm Z. |
| browOuterUpLeft/Right (0.85) | `eyebrow_outer.l/r`, `eyebrow_04.l/r` local +Z | 0.050 | Same direction as inner brow (up). |
| tongueOut (1.0) | `tongue00–14` local +Y, **each** | 0.004 per segment | Per-segment amounts accumulate down the chain, so the tip moves most — that is the extension. 0.004/segment → tip mean −52.7 mm world Y (forward, out of the mouth), −12.3 mm Z (slightly down). Extension amount only: no shape, direction or curl invented. |

DEF bones were **not** driven directly: `DEF-jaw`, `DEF-lip_*` and
`DEF-tongue_*` carry COPY_TRANSFORMS constraints from these controls,
so driving the controls deforms the meshes. The probes confirmed the
mesh verts move; the renders confirm it visibly.

Two probe catches worth recording:

- **Tongue direction was backwards on the first try.** Local −Y on the
  tongue chain drove the tip +0.77 m world Y (into the throat), because
  a tongue bone's local Y points toward its tail (forward, out of the
  mouth). Local +Y is the correct extension direction and is what the
  proof uses.
- **The first combo still came out looking neutral.** An unkeyframed
  pose is overwritten by the action when the render evaluates the
  frame. The fix (keyframe the combo pose in memory only, never saved)
  is in `proof_drive_qhala.py` (`do_combo`); the re-render shows the
  tongue clearly.

## Measured movement per still (evaluated mesh, vs neutral frame 7)

Units are metres in file space; the character is ~1.78 m tall.
Regions: lower lip = head verts near the lip centre; browL = head verts
near the left brow; tongue tip = tongue-mesh verts with rest Y < −0.08;
mouth width = mean X of left corner verts minus right corner verts.

| Still (timeline frame, values) | Lower-lip mean Δ | BrowL mean / max Δ | Tongue-tip mean Δ | Mouth width |
|---|---|---|---|---|
| neutral (7; all 0) | 0 | 0 / 0 | 0 | 0.1022 m |
| wide jaw (22; jawOpen 0.95) | +13.3 mm Y, −10.4 mm Z | 0 / 0.1 mm | +55.0 mm Y, −41.7 mm Z (see note) | 0.0948 m |
| pucker (37; mouthPucker 0.90) | +2.4 mm Y | 0 / 0.4 mm | 0 | **0.0487 m** (−53.6 mm) |
| brow raise (52; browInnerUp + both outer 0.85) | 0 | +6.5 mm Z / **+32.6 mm Z** | 0 | 0.1022 m |
| tongue out (69; tongueOut 1.0) | 0 | 0 | **−52.7 mm Y**, −12.3 mm Z | 0.1022 m |

Note on the jaw frame's tongue-tip row: with the jaw open, the tongue
mesh rides down and back with the jaw (its tip drops 41.7 mm and moves
back 55.0 mm). That is jaw-coupled movement, not tongueOut drive —
tongueOut is 0.0 on frame 22. It is anatomically the right behaviour
(the tongue sits on the jaw floor), and it is reported here rather
than folded into the tongue result.

Each state moved **only** its own region: the jaw frame shows zero brow
movement, the pucker frame zero brow/tongue movement, the brow frame
zero lip/tongue movement, and the tongue frame zero lip/brow movement.
Full numbers: `measurements.json`.

## What the renders show (720×720, Cycles, denoising ON)

- `still_07.png` — neutral: mouth closed, brows flat. Baseline.
- `still_22.png` — wide jaw: mouth visibly wide open, bright pink
  mouth interior. **Jaw open proved.**
- `still_37.png` — pucker: mouth narrowed to a small pursed shape,
  fangs at the corners. **Pucker proved.**
- `still_52.png` — brow raise: brow strips arched upward vs the flat
  neutral brows. At full frame the change looks subtle (the brow mesh
  is a thin strip), but the brow-region crop comparison
  (`brow_compare.png`: neutral left, brow raise right, same crop)
  shows it unambiguously — flat straight brow lines become raised
  inverted-U arches. **Brow raise proved, measured and visible.**
- `still_69.png` — tongue out on the timeline: **partial.** The
  extension is real (+52.7 mm measured), but the timeline's tongue
  segment runs with a **closed mouth**, so the tongue has no opening
  to exit through — it presses at the lip line and only two small pink
  points peek out. Extension mechanism proved; "tongue visibly stuck
  out" not proved by this frame alone.
- `still_combo_tongue_jaw.png` — **extra still, NOT a timeline frame**
  (labelled as such in the filename and here): tongueOut 1.0 with
  jawOpen 0.35, same tongue drive, no shape/direction/curl invented.
  The forked tongue is clearly out of the parted mouth. **Tongue-out
  proved visually with a parted jaw.** Any real tongue-out performance
  needs the jaw (or lips) parted at the same time; driving tongueOut
  alone against a closed mouth will not read on camera.

## Motion clip

- `seq/` — 30 frames, timeline frames 0, 3, 6, …, 87 (every 3rd frame),
  720×720, Cycles, denoising ON.
- `qhala_face_proof_clip.mp4` (37,768 bytes) — those 30 frames assembled
  with ffmpeg at 24 fps (1.25 s; ffprobe confirms 30 frames, 720×720,
  24/1 fps, clean decode), showing neutral → jaw → pucker → brow →
  tongue → back toward neutral in sequence.
- Clip render settings differ from the stills (see below): 16 samples,
  max bounces 6, diffuse 3, glossy 3, transmission 2, transparent 4,
  caustics off, texture cap 1024, denoising ON. Render threads were 2
  for frames f00–f06 and 4 for f09–f87; thread count does not change
  the pixels, and samples/bounces were identical across the runs, so
  the clip is uniform. The clip took four runs to complete: the first
  32-sample attempt was abandoned for speed, and a VM/service restart
  killed a later run mid-sequence — the sequence script skips frames
  that already exist on disk, so the resumed runs picked up exactly
  where the previous run stopped (17 frames banked before the restart)
  instead of re-rendering them.

## Render settings and compromises (stated plainly)

- Blender 5.2.0 LTS headless, Cycles CPU, 720×720, denoising ON
  (OpenImageDenoise), bright plain background (world grey 0.9), the
  file's own front lights kept (KeySun 3.0, Front area 600, Fill 400).
  No dark renders. Camera: head close-up at 0.85 m from the head,
  face forward.
- **32 samples for stills (not 64), 16 for the clip.** The saved blend
  carries 64, but the still render pass used 32 + denoising, and the
  clip used 16 + denoising with reduced bounces (see Motion clip):
  this VM is shared with a large sibling video batch (load average hit
  82 on 4 cores during this job) and higher sampling would roughly
  double already long CPU renders. A 16-sample clip frame was checked
  by eye and looks clean after denoising.
- **Texture cap 1024 (render-only, never saved).** Qhala's head alone
  carries six packed 4K textures; full-4K Cycles sync was OOM-killed
  three times (exit 137) while the sibling batch hogged RAM. Capping
  Cycles textures to 1024 for the render pass let the renders
  complete; the face stays fully textured, just softer. Pose,
  deformation and the saved blend are untouched by this.
- **Body and claws hidden from the render only** (camera frames the
  head; the body is out of frame). This also dropped five more 4K
  body textures from Cycles sync. Head, tongue, eyes, lashes and brows
  render in full.
- One Blender job at a time throughout. Two VM/service restarts
  mid-job wiped /tmp and killed render attempts; all proof files live
  in the workspace (not /tmp) and survived, and the renders were
  re-run/resumed after each restart (the sequence script skips frames
  already on disk).

## What still needs work

- **Tongue-out needs a parted mouth in the driver.** Map tongueOut to
  the tongue chain (as here) **plus** a small jawOpen/lip-part when
  tongueOut is high, or tongue-out will read as a lip-line poke on
  camera. The extension amounts themselves are correct.
- **Brow magnitude.** The brow drive works and the crop comparison
  proves the arch change, but at full frame it still reads subtly on
  Qhala's thin brow strips. If brows must read at a glance in a wide
  shot, raise the travel (e.g. 0.07–0.08) and re-check for forehead
  distortion — do not just claim the current amount is enough.
- **cheekPuff stays candidate-only.** It is not driven here (timeline
  value 0.0 on every frame) and the mapping's `cheek_forward` control
  is a forward control, not a verified puff/inflation control. A real
  puff still needs a deformation test of its own.
- **Other 46 ARKit shapes untested in motion.** The timeline only
  drives 5 shapes (plus outer brow). Smile/frown/blink/eye-look/nose
  directions and magnitudes are still unverified — the mapping gives
  the bones, but each needs the same probe-then-render treatment
  before it is claimed working.
- **Head shape keys unused.** The head mesh carries `eyebrow up`,
  `pucker`, `blink`, `smile` etc. shape keys, but only Fang keys have
  drivers in this file; this proof drives bones only, per the mapping.
  Whether the bone path and the shape-key path agree is untested.
- **Jaw rotation sign/axis is now verified for Qhala only** (local X,
  positive = open). Other models' jaw axes must be probed, not copied
  from this result.

## Files

- `proof_drive_qhala.py` — the Blender 5.2 headless script (drive,
  stills, combo, seq modes) with the drive table documented in its
  header.
- `qhala_face_proof.blend` (123,335,084 bytes) — driven scene, 90
  keyframed frames; source work blend untouched.
- `measurements.json` — per-still measured mesh movement.
- `still_07.png` (604,500 B), `still_22.png` (607,563 B),
  `still_37.png` (607,128 B), `still_52.png` (606,548 B),
  `still_69.png` (605,199 B) — the five timeline stills, 720×720.
- `still_combo_tongue_jaw.png` (609,174 B) — extra tongue+jaw still.
- `brow_compare.png` (149,330 B) — brow-region crop, neutral (left)
  vs brow raise (right), cropped from the two real stills.
- `seq/f00.png … f87.png` — 30 clip frames, 720×720.
- `qhala_face_proof_clip.mp4` (37,768 B) — 30 frames at 24 fps, 1.25 s,
  verified by ffprobe (720×720, 30 frames) and a clean decode check.
- `stills.log`, `combo.log`, `seq.log` — render logs.
