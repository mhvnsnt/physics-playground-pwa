# Video 10 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Tahilah Carroll Carroll | Share: https://www.facebook.com/share/r/1Cdqgz3tYD/ | Canonical: https://www.facebook.com/reel/2332075257551227
Status: TRACKED. Duration: 10.49 s, fps: 27, file: v10-tahilah.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Body-care movements (2 movements)
Caption: You take care of business. Let's take care of the body that carries you through it. These 2 movements help improve sp...
Motion: Two body-care movements in 10.5s. Hip centre y 0.413-0.572 (sd 0.057, largest vertical range in the set after filtering — a drop/rise movement), hip centre x 0.331-0.659 (sd 0.120, large lateral travel), shoulder-hip vertical -0.060 to +0.111 (sign change = torso goes from upright to bent/leaning, the widest torso swing). Retarget: spine + pelvis, split at the movement change; do not loop as one move.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 142 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 95, face detection rate: 0.0,
  pose detection rate: 0.979, hands rate: 0.916.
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
