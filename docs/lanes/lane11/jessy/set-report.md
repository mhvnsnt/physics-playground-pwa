# Jessy 2.0 — full animation set report (Lane 11)

## Deliverables (fill measured numbers when render + export finish)

- Textured render (bright Pass 1 still): TBD — taken from the set render
  (idle mid-frame, bright plain background, 480×480, Cycles 8, simplify 1).
- Motion videos: `lane11-work/jessy/jessy_<clip>.mp4` per clip +
  `lane11-work/jessy/jessy_full_set.mp4` (combined, 12 fps).
- Phone GLB: `lane11-work/jessy/jessy_phone_set.glb` (baked NLA, force-sampled).
  Verification: `lane11-work/jessy/glb_verify.json` (animations, joints, textures).
- Bone map: `lane11-work/jessy/bone-map.md`.
- Live mini in app: NOT proven (deploy blocked elsewhere) — NOT claimed.

## Clip list (all AUTHORED, all loop-clean, 24 fps)

| Clip | Frames | Seconds | Notes |
|---|---|---|---|
| idle | 60 | 2.5 | Full-body breathing, relaxed arms, jiggle 0.04 rad |
| walk | 48 | 2.0 | Arms opposite legs, hip sway, jiggle 0.07 rad |
| sit | 72 | 3.0 | Seated hold + breathing, arms relaxed |
| lean | 72 | 3.0 | Side lean, left hand on hip |
| dance | 96 | 4.0 | Hip sway, alternating arm raises, jiggle 0.08 rad |
| lie | 72 | 3.0 | Tipped back on root, legs extended, arms at sides |
| wave | 60 | 2.5 | Right arm wave, left relaxed |
| reach | 60 | 2.5 | Both arms forward reach |
| hands_on_hips | 60 | 2.5 | Both hands on hips, chest up |

Rendered video sampling (throughput choice, stated plainly): motion preview
videos are 360×360, Cycles 4 samples + denoise, simplify Subsurf 1 — because
480×480 / 8-sample frames run 170–250 s each under this VM's sibling load
(Qhala's job measured the same). Steps: idle 4 (15f @ 6 fps), walk 3 (16f @
8 fps), sit/lean 4 (18f each @ 6 fps), dance 4 (24f @ 6 fps), lie 4 (18f @
6 fps), wave/reach/hands_on_hips 4 (15f each @ 6 fps) = 154 frames. The GLB
holds the full 24 fps clips; videos are sampled previews of the same clips,
not different motion. The Pass 1 still is 480×480, Cycles 8 samples.

## What was verified

- FK/IK switch repair (working copy only): 14 ORG bones, FK 1 / IK 0.
- Arms: relaxed baseline L -0.9 / R +0.9 rad (measured: local Z lowers the
  arm on this rig); walk frame 7 + sit frame 37 visually confirmed — arms
  hang at sides, never T-pose in motion.
- Original blend untouched (27,588,506 B source copy used for the build).
- 1 skin normal map missing (author's local path, source state, render
  continues textured).

## Still owed (honest)

- Live mini in app (deploy work).
- True Wiggle Bones bake (addon not installed; jiggle here is authored
  lag/settle keys, labelled as such, amplitudes above).
- Mocap walk retarget (walk-fix job; this lane's walk is AUTHORED).
