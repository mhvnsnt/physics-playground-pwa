# Pond 471 W1 — YAW FIX (Jay's correction, 2026-11-07 ~10:42)

## The decision (measured, not guessed)

**Net yaw applied: +45° from the un-yawed v5smooth base** (`v471-pond-v5smooth-yaw45pos.blend`).
Full re-render running to `v471-pond-w1smooth-yaw45-frames/` (236f, 1868–2103).

**Why +45°, not net +90°:** Jay said "double the yaw in the opposite direction".
The delivered video was −45°. "Double the yaw in the opposite direction" = rotate by
90° from where it is (−45° → +45°). That is the natural reading of the words as an
ACTION, and the probes prove it is the correct geometry:

- **+90° net (probed f1985): WRONG.** Her head fills the whole frame (giant, back of
  head at the camera), body hidden behind it, hand sticking up at the top, feet tiny
  at the bottom. The body points straight at the camera — extreme foreshortening.
  Does NOT match the source, which shows her full body spread horizontally.
  Probe: `yaw_probe90/frame_1985.png`. Cam dist 5.52m, eff_height 3.37.
- **+45° net (probed f1985): MATCHES.** Head upper-left, feet lower-right, body
  diagonal across the frame, tops of feet visible (like the source), face visible.
  Probe: `yaw_probe45pos/frame_1985.png`. Cam dist 11.42m, eff_height 6.97.
- **−45° net (delivered, probed f1985): WRONG direction.** Feet/knees loom large in
  the foreground, SOLES of feet face the camera (source shows the TOPS of her
  sneakers, never the soles). Head small/far. Probe: `yaw_probe/frame_1985.png`.
  Cam dist 10.25m.
- 4-way comparison (source | −45 | +90 | +45) at f1985:
  `sbs_src_render/yaw4way_f1985.png`.

Both yaw blends were made from the UN-YAWED `v471-pond-v5smooth.blend`
(armature rotation was (0,0,0) before; NOT stacked on −45°):
- `v471-pond-v5smooth-yaw90.blend` — rotation (0,0,90.0), 15,012,419 B
- `v471-pond-v5smooth-yaw45pos.blend` — rotation (0,0,45.0), 15,012,681 B

**Output filename:** the task named it `v471-pond-thrusts-smooth-yaw90.mp4`, but that
name would be a lie — the render is +45°, not +90°. The file will be
`v471-pond-thrusts-smooth-yaw45.mp4` (honest name). The parent can explain to Jay:
"double the yaw in the opposite direction" = rotate 90° from −45° → net +45°; the
net-+90° probe is visibly wrong (giant head, body hidden) and is in the 4-way
image as proof.

## Side-by-side discrepancies (source vs render, f1867/f1985/f2041/f2102)

1. **ORIENTATION / YAW (the big one):** −45° had feet toward camera, head away.
   Source has head toward camera (head big/near, feet smaller/far). Fixed by +45°.
   Verified by the 4-way probe above.
2. **FEET — tops vs soles:** source feet are FLAT on the floor (sneakers planted,
   tops visible). −45° render showed the SOLES (feet rotated toward camera).
   +45° render shows the TOPS of the feet (matches source direction). RESIDUAL:
   the feet still DANGLE (point down, no floor modelled, foot bones not keyed by
   the retarget) instead of lying FLAT on a floor. This is a retarget change
   (foot-bone keying from source ankle→toe vectors), NOT a yaw/re-render fix —
   reported honestly, fix plan owed, not blocked on in this pass (Jay flagged
   the yaw, not the feet; feet were already a known limit in v3/smooth).
3. **KNEES/THIGH:** source 2D thigh-from-vertical at f1985 = L 59.2°, R 71.0°
   (diagonal up-right). Render thighs read ~45° in the −45° version. Re-measure
   on the +45° render after it finishes (the apparent angle changes with yaw).
4. **ARMS:** source f1985 has BOTH arms reaching up over her head. Render has
   left arm up, right arm folded across chest/belly. Right-arm visibility in the
   source is low (occluded) — a motion-completion/visibility issue, not a yaw
   issue. Left arm matches.
5. **FRAMING:** +45° framing is comparable to the source (she fills the width,
   ~36% of frame height; source ~35%). Camera is fixed (union bbox over the full
   clip) so no pops. No change needed.
6. **TIMING:** correct by construction (frame mapping: Blender f1985 = source
   f1985). Source hip-y trajectory: the thrust set has multiple reps; hip-y
   minima cluster at f1895–1898 and f2102 (end leg-lift), f1985 hip_y 0.5500 vs
   f1867 rest 0.5604 — f1985 is a thrust rep (hips raised), not the global
   minimum. Timing verified visually in the side-by-sides (peak and leg lift
   land on the same frames in source and render).
7. **TORSO lean:** reads correctly (spine 67.6° from vertical). No fix needed.

## Render status

- Driver: `run_chunks_471w1smooth.sh` (16-frame chunks), blend
  `v471-pond-v5smooth-yaw45pos.blend`, frames dir
  `v471-pond-w1smooth-yaw45-frames/`, 1868–2103, started 16:53:32.
- Log: `render_yaw45pos.log`. Waiter (proc_b13e6e0cdc5d) polls every 60 s.
- BLENDER-LOCK held by this agent (6fb4cf1c). 295 agent ON HOLD until released.

## Still to do after the render

1. Encode frames → `v471-pond-thrusts-smooth-yaw45.mp4` (libx264, 30 fps, 236f).
2. SHA + size + frame count verify.
3. Watch the full mp4 end to end + 15-frame consecutive sheets across the thrust
   peak (f1985) and the old snap windows (f1941, f2041) + side-by-side sheets
   (source vs +45° render).
4. Frame-diff numbers (median/max) vs the smooth video.
5. Release BLENDER-LOCK. Report to parent.
