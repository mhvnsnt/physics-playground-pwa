# Video 114 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Regina Jackson | Share: https://www.facebook.com/share/r/1Gh3PSfG73/ | Canonical: https://www.facebook.com/reel/1828785818437034
Status: TRACKED. Duration: 25.750998 s, fps: 30, file: v114.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (13:08 batch)
Caption: It’s time to pull out the real deal
Jeans for this cool weather! 

What’s your favorite jeans? 

#wrangler
#levis
#bodacious
Motion: hip centre x 0.3503-0.8681 (sd 0.0781) — lateral travel hip centre y 0.4839-0.8137 (sd 0.0662) — vertical bounce shoulder-minus-hip vertical -0.5502 to -0.2985 (sd 0.0485) — torso length in frame changes as the torso bends/leans hip width 0.0038-0.2851 (sd 0.0709) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 386 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 258, face detection rate: 0.074,
  pose detection rate: 0.996, hands rate: 0.597.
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
