# Kiriko — inhuman walk relabel + new walk

Date: 2026-11-03. Order from Jay ~12:05, replying to Kiriko motion:
"she is moving very weird and inhuman like as well — save that as inhuman walk,
and get her walking sexier and any real animations that would fit her attached."

## Relabel (file kept, entry renamed, NOT counted as her normal walk)

- Old motion kept unchanged: `~/workspace/fullbody-demos/kiriko/kiriko_pass2_motion.mp4`
  (AUTHORED_LIFE, frames 0001–0091 in the same folder).
- New label: **INHUMAN_WALK** — kept for reference, never presented as Kiriko's
  normal walk, never counted in her walk total.
- Reason: Jay's words above, 2026-11-03 ~12:05. The authored motion's arm/body
  timing reads stiff and inhuman; it is replaced, not deleted.
- Library note for parent push: Kiriko's animation-library entries
  `kiriko_authored_idle_60` (idle, not a walk) and
  `kiriko_retarget_v01_spine_stretch` (spine stretch, not a walk) are unchanged.
  The AUTHORED_LIFE motion is now filed under INHUMAN_WALK, and her normal walk
  is the RETARGETED walk below.

## New walk (replaces the inhuman one)

- Source: CMU Graphics Lab Motion Capture Database, subject 07 trial 01,
  file `07_01.bvh`, BVH frames 172–300, downsampled every 4 frames to 33 keys
  at 30 fps, in-place loop. Same cycle as Adri and Jessy.
- Licence: CMU — free for all uses, may be copied/modified/redistributed,
  may NOT be resold as motion data directly. Attribution on publication:
  "The data used in this project was obtained from mocap.cs.cmu.edu.
  The database was created with funding from NSF EIA-0196217."
  Use here is private, non-commercial, not resold, not published as data.
- Rig: original Kiriko (SultryRenders, NOT curvy), source
  `real-model-demo-v2/_kiriko/Kiriko blacked/Kiriko Blacked.blend`, posed
  through `Kiriko_RIGIFY` FK controls only — Daz `Kiriko` bones only copy them
  and were NOT keyed directly.
- Arms fix: Kiriko_RIGIFY rest arms are an A-pose (direction 0.672, 0.025, -0.741,
  about 48 degrees out), not a full T-pose, so the base arm-down offset is
  0.6 rad (L -0.6, R +0.6), not Jessy's 1.2. Walk delta added on top.
  Arms: relaxed, down, opposite legs, elbows slightly bent (forearm base 0.3).
- Lighting: the source file has NO camera and NO lights, so the render adds
  bright studio lighting (grey world, SUN + AREA), per Jay's order: bright
  lighting, no dark lighting unless he asks.
- Jiggle: NOT baked in this walk. Kiriko's pectoral bones (`lPectoral`,
  `rPectoral`) carry COPY_TRANSFORMS constraints, so direct jiggle keys on
  them would be overridden, and there is no named butt bone in the Genesis
  rig — none invented. Jiggle for Kiriko is still owed (Wiggle bake route).
- Real animations attached to Kiriko (real clips, licence/source recorded):
  1. WALK_RETARGETED_CMU07_01 — this walk (CMU, see licence above).
  2. kiriko_retarget_v01_spine_stretch — earlier retarget, spine stretch
     (from video-mocap, NOT a walk, kept as a stretch, not a walk).
  3. kiriko_authored_idle_60 — authored idle (NOT a walk).
  No dance was retargeted as a walk. No commercial game file was copied.
