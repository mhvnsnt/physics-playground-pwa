# Video 5 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Aida Ortiz | Share: https://www.facebook.com/share/r/1CBpNmA9oy/ | Canonical: https://www.facebook.com/reel/1011471464799521
Status: TRACKED. Duration: 75.94 s, fps: 29.97, file: hip-openers-aida.mp4.
NOTE: the master index entry for this video carries a different share/canonical link; the values above come from the original motion-notes record matched by video number, and the index mismatch is flagged for correction, not silently copied.

## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Hip opening exercise
Caption: Steal these hip openers and thank me in the comments
Motion: Gym, red floor, bench support. Longest clip (75.9s), a sequence of kneeling hip openers: one knee down, other foot forward on bench/floor, hips opening side-to-side, torso upright, arms on bench. Hip centre y 0.541-0.659 (sd 0.019), hip centre x 0.344-0.723 (sd 0.063, lateral opening), hip width 0.001-0.104 (stance/kneel changes). Retarget: thigh/shin/foot chains, pelvis rotation, kneel contact (knee on floor, foot planted) — best hip-range reference in the set; split into per-exercise clips at retarget time, do not use as one 76s loop.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: present (descriptive filename, see face-mocap-index.md) data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 759, face detection rate: 0.0,
  pose detection rate: 1.0, hands rate: 0.369.
- Face class: NO face frames (face not visible in sampled frames — not a missing file).
- Face file in the sampled pass is a DERIVED table (blink, gaze, brow, jaw, pucker) — it does
  NOT contain the 478-landmark face mesh or the 52 blendshape categories. Full-frame mesh +
  blendshapes were added in this backfill ONLY for the 30 face-rich videos (face rate >=50%);
  this video is NOT in that set.

## Honesty rules carried forward
- All values are MediaPipe-derived 2D estimates, NOT ARKit/Rokoko/face-suit, NOT cm, NOT 3D depth.
- Widths are normalised/pixel units only; circumferences are pi x width proxies, NOT tape measures.
- Jiggle figures are detrended-motion PROXIES, NOT measured tissue displacement.
- No values are filled in where a part is not visible. No tongue channel exists in these tracks;
  a tongue layer would need a tongueOut-capable tracker or hand-authored motion, never faked.
- No retarget is claimed from these CSVs; they are tracking data, not playable clips.
