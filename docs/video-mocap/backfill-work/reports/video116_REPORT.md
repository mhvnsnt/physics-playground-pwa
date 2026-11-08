# Video 116 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: JoJo K. Marshall | Share: https://www.facebook.com/share/r/19D3bxjwJh/ | Canonical: https://www.facebook.com/reel/1126861963285926
Status: TRACKED. Duration: 15.045011 s, fps: 30, file: v116.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (13:57 batch 3)
Caption: Happy Halloween 👮🏽‍♀️🚔🚔🚔🚔🚔
Motion: hip centre x 0.3807-0.4837 (sd 0.024) — lateral travel hip centre y 0.6623-0.7942 (sd 0.0211) — vertical bounce shoulder-minus-hip vertical -0.3578 to -0.2684 (sd 0.0101) — torso length in frame changes as the torso bends/leans hip width 0.003-0.1844 (sd 0.056) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 226 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 151, face detection rate: 0.424,
  pose detection rate: 1.0, hands rate: 1.0.
- Face class: PARTIAL face (>0%, <50%).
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
