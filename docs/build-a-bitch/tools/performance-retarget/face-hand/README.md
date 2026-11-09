# face-hand — face + hand performance retarget module

Part of the Build-A-Bitch **performance-retarget** tool (sibling module:
`../body-gait/` for full-body gait). This module recreates a tracked
face/hand performance — face channels, jaw, head, one hand with palm
orientation and finger curls — on a roster model's own rig, and proves it
against the source with numbers, not eyeballs.

Proving case: the Katyana reel performance (391 frames, 30 fps, 576×1024:
chin-on-hand → finger cheek-pull grin → long tongue-out) recreated on Adri
(`examples/adri/Adri.glb`, 52 bone-driven face channels), after the owner
rejected the v1 proof on 2026-11-09 (palm turned the wrong way most of the
video; mouth did not open wide enough; cheeks/jaw did not stretch like the
source; v1 used hand-shaped envelopes, a phase template for the hand,
by-eye gains). V2 answers that rejection point by point:

- **Nothing hand-tuned.** Every driven quantity comes from the tracked
  source or from a measured rig-response curve. The one scalar that looks
  like a gain (the jaw driver constant) is *derived*: a probe sweep
  measured lip separation vs jaw-bone angle on the rig itself and picked
  the angle that reaches the source's maximum measured opening plus
  margin (0.65 rad; the response is linear, 1.377 IOD per radian).
- **Palm orientation is solved, not templated.** The palm frame is read
  directly from MediaPipe's metric world landmarks (finger direction =
  wrist→middle-MCP, knuckle axis = index-MCP→pinky-MCP, dorsal normal =
  cross product). The world→physical sign convention is chosen once, by
  agreement with the independent image-landmark palm normals (winning
  convention median disagreement 12.5° vs 99–129° for the alternatives).
  A PnP/Procrustes fit between MediaPipe's image and world landmark heads
  was tried and rejected on evidence: best reprojection over focal
  {411…900} × {EPNP, IPPE, ITERATIVE} was 11–22 px on a ~250 px hand —
  the two heads are not pinhole-consistent, so fitting them against each
  other corrupts the rotation. That 12.5° cross-head disagreement is the
  tracker's own uncertainty floor and is reported in the delta table.
- **All geometry lives in physical space.** Cross products taken in the
  y-down image listing are mirrored; pass 1 of this redo stored palm
  frames that flipped handedness through the harness camera map
  (det −1), corrupting the hand quaternion (norm 0.71) and costing ~36°
  mean palm error. Everything is now computed in right-handed physical
  viewer space (x right, y up, z toward viewer), and the head frame is
  GEOMETRIC — built from the landmarks themselves (origin at the nose,
  X toward her left from the iris line, Y up from the chin→eye line,
  Z = X×Y), never from the face matrix's axis convention. The same
  frame is rebuilt on the rig from its own eye/lip geometry, so source
  and target constructions are commensurate by definition. The palm
  chain is additionally pinned by synthetic tests: known palm frames
  fed through the harness reproduce to printed precision, and every
  stored palm frame is checked to be a proper rotation.
- **Landmark left/right is verified, not assumed.** lm61 is her RIGHT
  mouth corner (canonical-face labelling), confirmed against the pull
  still and by displacement magnitude; an early pass of this redo had
  the corner labels swapped, which mirrored the corrective targets.
- **Mouth/jaw/cheek amplitudes are closed-loop.** Pass 1 renders the
  feed-forward solve; the harness measures the posed rig (lip separation,
  mouth width, corner positions in the head frame, achieved palm normal);
  pass 2 inverts the *measured* response curves for jaw and stretch and
  emits a world-space corrective deformation layer for the residual
  corner error, split across lip-corner / nasolabial / cheek bones —
  the cheek flesh-drag the v1 proof lacked.
- **Framing is measured, not eyeballed.** The render camera is solved
  from the source's own framing statistics (inter-ocular distance =
  0.283 of frame width, eye line at 0.365 of frame height, cup beat) by
  projecting the rig's measured eye positions through the virtual camera.

## Pipeline

| step | file | what it does |
|---|---|---|
| track | `src/track.py` | MediaPipe Face Landmarker (478 landmarks + 52 blendshapes + face matrix) and Hand Landmarker (21 image + 21 metric world landmarks) over every frame → `tracked_v2.json` |
| measure | `src/measure.py` | the target spec: per-frame mouth height/width and corner offsets (IOD units), jaw drop, palm normals, per-beat table (`source_measurements.md/json`) |
| calibrate | `src/capture.py calib` + `src/jawprobe.py` | sweeps each driver on the rig and records the measured response; probes raw jaw angle vs lip separation to set the jaw driver constant |
| solve | `src/solve.py` | feed-forward solve (response-curve inversion for jaw/stretch, palm frame from world landmarks, 3D finger curls); with `--achieved`, pass 2: measured-residual jaw adjustment + corrective corner layer. Pass 3 (redo): re-run against the pass-2 render's measurements and ADD the new corrective split to the previous one — the split delivers ~half its travel through the skin weights, so one pass under-closes by design |
| tongue | (in `src/solve.py` output, replaced by measurement) | the tongue channel is driven by the MEASURED source tongue series: pixel segmentation of the source video (`examples/katyana-adri/source_jaw_tongue.md/json`) inverted through the probed rig response (see `src/probe.py` sweep mode) |
| frame | `src/solve_framing.py` | solves the render camera from the source's framing statistics |
| capture | `src/capture.py` | `measure` mode: pose every frame and record achieved measurements (fast, no screenshots); `capture` mode: also writes PNG frames for the video |
| verify | `src/verify.py` | the delta table: achieved vs target per beat (mouth height/width error, corner error, palm-angle error, fingertip-to-corner distance) |
| probe | `src/probe.py` | vertex-level probe on the posed rig (runs a harness copy so a live capture is never disturbed): tongue protrusion below the lower lip, teeth verts projecting into the mouth aperture, tongue↔lip near-contact patch (the COLLISION-PENDING measurement); `sweep` mode measures the tongue driver's response curve |
| proof | `src/grab_frames.py` + `src/compose_proof.py` | grab single frames of a solve; compose the side-by-side proof plates (source vs Adri at matched timestamps, measurements on the plate) |
| harness | `harness/index.html` | Three.js rig harness: channel drivers from `docs/face-tongue/mappings/adri.json`, two-bone arm IK to the measured wrist, palm orientation set from the solved palm frame through her own bone-local palm frame, corrective world-space bone translations applied post-pose |

Models: `face_landmarker.task` is the repo-vendored copy under
`docs/build-a-bitch/vendor/mediapipe-tasks-vision/`; `hand_landmarker.task`
(MediaPipe, Apache-2.0) is fetched at setup — see `src/track.py` header.
The harness runs `Adri_small.glb`, a vertex-reduced derivative of
`examples/adri/Adri.glb` with the identical skeleton and channel mapping
(the full 85 MB GLB is the shipping asset; the reduced build exists so the
tool runs interactively).

## Deformation-source note (the shape-key question)

The preferred deformation source was Adri's own Blender source
(`Adrii_v5.2.blend`, 557 shape keys — the shipped GLB carries zero morph
targets; her face is bone-driven). That blend was searched for and **not
recovered**: full local-workspace find (absent), GitHub release-asset
sweep across `mhvnsnt/physics-playground-pwa`, `mhvnsnt/western-heart`,
`mhvnsnt/clouddog-storage` (no Adri blend among the assets), and prior
lanes' Oct/Nov 2026 TeraBox checks surfaced only unrelated blends. Per
the fallback rule, this module therefore drives the bone rig at full
measured amplitudes plus the measured corrective layer above, and says
so. If the blend is recovered later, the same solve output can drive her
shape keys through the PR #104 (Megami) morph pipeline without changing
the tracking, measurement, or solve stages.

## Named gaps (measured honesty)

- **Tongue is measured in extent, not in direction.** MediaPipe has no
  tongue channel, so the redo segmented the tongue in the source pixels
  (colour classifier anchored at the mouth + a mouth-closed veto; the
  chin-on-hand shadow streak is tongue-coloured and is rejected by the
  veto; hand-read cross-checks within ~0.02 IOD). The measured vertical
  extent drives `tongueOut` through the probed rig response. What is
  NOT reproduced: the source tongue exits laterally first (~f190–210);
  the rig's tongue driver has no lateral channel. Achieved vs measured:
  pull |err| mean 0.010 IOD, hold median 0.475 vs 0.471.
- **No tongue→lip collision response in the solve.** Lips are posed by
  channels + corrective only; where the posed tongue reaches the posed
  lower lip it is not pushed aside. 109 of 174 pull frames are marked
  COLLISION-PENDING in the DELTA-REPORT (measured contact patch ≥ 3
  tongue verts within 2 mm of lower-lip verts while extended) for the
  collision-system lane; 33 extended frames are contact-clean.
- **Upper-lip retraction is not a solve target.** The solve targets lip
  separation, width, and corner positions; the source's upper-lip raise
  at the grin is only partially reproduced through them, and probe
  upper-teeth exposure stays low (see DELTA-REPORT #2). Teeth geometry
  itself is present and audited (`teeth_tongue_audit.md`): real tooth
  rows, ivory atlas with no bright-white pixel.
- **Tracker consistency ceiling.** MediaPipe's image and world landmark
  heads disagree by ~12.5° (median) on palm orientation and are not
  pinhole-consistent below ~11–22 px reprojection on this clip; the
  palm-angle errors in the delta table cannot go below that floor with
  this tracker.
- **Wrist depth** rests on the stated population constant for iris
  diameter spacing (0.063 m) plus an apparent-size model from the
  world-landmark skeleton; x/y come from the image landmarks directly.
- **No blink channel was added by hand**; eye channels pass through from
  the tracked blendshapes at 1.0 like every other non-solved channel.

## Proving-case outputs

`examples/katyana-adri/` holds the target spec
(`source_measurements.md`), the measured jaw/tongue series
(`source_jaw_tongue.md/json`), the teeth+tongue geometry audit
(`teeth_tongue_audit.md`), the achieved-vs-target `DELTA-REPORT.md`
(per-critique verdicts, jaw degrees, tongue table, COLLISION-PENDING
frame list), the final solve (`render_data_final.json`), its delta
table (`delta_final.md`), the vertex-probe results (`probe_final.json`),
and three side-by-side proof plates (source vs Adri at the
chin-on-hand, cheek-pull grin, and tongue-out beats). The side-by-side
proof video (reference left, Adri right, same timing) is delivered
with the lane report.
