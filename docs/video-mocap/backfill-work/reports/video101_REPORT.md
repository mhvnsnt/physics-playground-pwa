# Video 101 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Happiness Zungu | Share: https://www.facebook.com/share/r/1CoqZvGWj4/ | Canonical: https://www.facebook.com/reel/1092117246692825
Status: TRACKED. Duration: 25.266667 s, fps: 30, file: v101.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (13:04 batch)
Caption: Don’t forget to skip 🌸 same girl different days and outfits  #fypシ゚viralシ #skippingropechallenge  #trendingreelsvideo  #gymlifefitnessmotivation
Motion: hip centre x 0.3337-0.5854 (sd 0.06) — lateral travel hip centre y 0.3688-0.6942 (sd 0.0734) — vertical bounce shoulder-minus-hip vertical -0.2353 to -0.1095 (sd 0.0263) — torso length in frame changes as the torso bends/leans hip width 0.001-0.1654 (sd 0.0403) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 379 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 253, face detection rate: 0.0,
  pose detection rate: 1.0, hands rate: 0.285.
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
