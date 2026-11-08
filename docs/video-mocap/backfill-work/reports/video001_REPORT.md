# Video 1 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Tasha Philips | Share: https://www.facebook.com/share/r/14toBTCGsQo/ | Canonical: https://www.facebook.com/reel/28926721340333884
Status: TRACKED. Duration: 28.77 s, fps: 30, file: spine-stretch-tasha.mp4.
NOTE: the master index entry for this video carries a different share/canonical link; the values above come from the original motion-notes record matched by video number, and the index mismatch is flagged for correction, not silently copied.

## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Spine stretch / forward bend + backward arch
Caption: Spine stretch #fyp #vira #yogatasha activebodies
Motion: Gym, green turf, feet wide. Repeated continuous spine stretch: forward hip hinge, torso lowering toward horizontal, arms extended forward/overhead, then backward spinal arch, torso leaning back, arms overhead. Hip centre y 0.534-0.590 (sd 0.006, very stable base), hip centre x 0.498-0.606 (sd 0.017, side shift with hinge), shoulder-hip vertical -0.141 to -0.008 (sd 0.045, torso length in frame collapses as it hinges forward). Retarget: spine chain (abdomenLower/Upper, chestLower/Upper, neck), hips, shoulders; loopable hinge-arch cycle, no contact change (feet planted), weight stays on feet.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: present (descriptive filename, see face-mocap-index.md) data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 288, face detection rate: 0.0,
  pose detection rate: 1.0, hands rate: 0.681.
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
