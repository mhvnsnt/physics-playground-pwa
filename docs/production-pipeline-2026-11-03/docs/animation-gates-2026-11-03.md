# Animation recovery — gates, sources, and the rejected-work rule

## Sources, in priority order

1. **TRIPPEDD characterizer (verified at HEAD, see repo audit).**
   `tools/characterizer/` in `mhvnsnt/TRIPPEDD-Production-studios-`:
   bone-mapping profiles, constraint-driven bake (key through the
   driver/FK bone, or mute + record `characterizer_muted_kept`), and
   frame-conjugated rotation transfer (`q′ = A·q·A⁻¹`). Reuse this
   method first — it fixes the two failure modes that produced the
   rejected walks (knees backwards, shoulders wrong). Check the repo
   LICENSE before copying any file; record licence per file; attribute.
   Do NOT copy TRIPPEDD characters/puppets/FLA assets into Physique Lab.
2. **CMU 07_01 retarget already on disk** (`~/workspace/walk-fix-2026-11-03/`,
   subject 07 trial 01, frames 172–300, 33 keys @30 fps, in-place loop,
   CMU free for all uses, may NOT be resold as motion data, attribution
   on publication: mocap.cs.cmu.edu, NSF EIA-0196217). Usable as a
   fallback, but its v1 Adri/Jessy results were rejected as wobbly —
   the v1 result must not be reused as-is.
3. **FreeMoCap** (open source, video-based mocap, 3D skeleton
   reconstruction, Blender export) and **MediaPipe** (open source, body
   landmark detection) — prioritized open sources for new captures
   from Jay's study videos.
4. **Rokoko Vision free tier** — video-to-mocap, FBX export on its free
   Starter plan, advertised 30 seconds of AI video processing per month.
   Limited. Do NOT build the pipeline around it.
5. **Never:** commercial game mocap files, paid mocap software bought
   without Jay, dance clips retargeted as walks.

## Rebuild order

Adri first, then Jessy, then Kiriko, then Qhala — each per its own rig:
Adri `Adri Rig` 727 bones, Jessy `Rig.BloodySussy` 525 bones, Kiriko
`Kiriko_RIGIFY` 624 bones (Genesis 246 bones only copy, never keyed
directly), Qhala `qhala_rig` 1,463 bones with measured `bip_` names
(never assume Rigify names for Qhala). Measure the rest arm direction,
add the base arm-down offset that brings arms to ~15° out, then add the
walk delta. Verify on screen at frame 1 AND mid-walk before calling
arms fixed. Full textured character, hair + full body features on,
obstructive clothing only hidden, originals untouched, working copy only.

## Quality gates — ALL must pass before delivery

Recorded by `scripts/qc_animation.py`. Visual gates default NOT PASSED
until a visual inspection is recorded with the video file named.

- Full-body animation, not just upper-body movement.
- Correct left/right leg articulation.
- Knees bend in the correct direction.
- Feet contact the ground.
- No sliding during planted-foot phases.
- Natural hip and shoulder movement.
- Correct weight transfer.
- No rig explosions or disappearing body parts.
- Original character proportions preserved.
- Full textured character in the final video.
- Video proof and frame-by-frame QC.

**A successful retarget script is NOT proof of a successful animation.
The rendered character must pass visual inspection.**

## Owner-rejected work — labels stand, forever, unless Jay re-approves

- Adri CMU v1 = CLUMSY / EXTREMELY_CLUMSY_WALK. Not her normal walk.
- Jessy CMU v1 = CLUMSY. Not her normal walk.
- Kiriko AUTHORED_LIFE demo = INHUMAN_WALK. Not her normal walk.
- Adri AUTHORED_LIFE demo = ZOMBIE / FRANKENSTEIN_MUMMY_WALK.
  Halloween/zombie characters only.
- Kiriko belly poke v1 = LOW_QUALITY_FRONT_UNTEXTURED. Not proof.
  Redo: side angle, textured, contact visible.
- No rejected label may be silently dropped, renamed back to "normal",
  or counted in a character's animation total. The animation library
  count stays 10 clips / 9 characters until a NEW clip passes all gates.

## Feminine walk requirements (Jay's order, 2026-11-03 ~14:18)

Actual sexy feminine walks, not generic gait: hip sway, weight shift,
relaxed arm swing opposite legs, steady head, smooth (filtered, no
wobble), foot sliding cleaned, loop first=last pose AND velocity,
root motion in place. Jiggle: lagged keys first, real Wiggle bake where
the rig allows (Adri pectoral script exists — run it; Kiriko pectoral
COPY_TRANSFORMS blocks direct keys, no named butt bone in Genesis rig —
none invented, Wiggle route owed).
