# Video 2 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: makyia00 | Share: https://www.facebook.com/share/r/1HiqJAyKfH/ | Canonical: https://www.facebook.com/reel/28873707832282597
Status: TRACKED. Duration: 12.61 s, fps: 30, file: hip-glute-front-makyia.mp4.
NOTE: the master index entry for this video carries a different share/canonical link; the values above come from the original motion-notes record matched by video number, and the index mismatch is flagged for correction, not silently copied.

## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Hip/glute jiggle, front view
Caption: 
Motion: Mirror selfie, front view, standing. Hip sway side-to-side with bounce: hip centre x 0.348-0.798 (sd 0.109, widest lateral travel in set), hip centre y 0.499-0.630 (sd 0.027, vertical bounce), hip width 0.011-0.164 (perspective/stance change, not a body measurement). Retarget: pelvis + thigh chains, butt jiggle chains driven by hip-centre oscillation with lag/settle after each sway peak; torso stays near-upright (shoulder-hip vertical -0.235 to -0.133, sd 0.016).

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: present (descriptive filename, see face-mocap-index.md) data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 126, face detection rate: 0.0,
  pose detection rate: 1.0, hands rate: 0.0.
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
