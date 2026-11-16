# Video 76 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: D’anna Stewart | Share: https://www.facebook.com/share/r/19cZEHysKG/ | Canonical: https://www.facebook.com/reel/1967331244228899
Status: TRACKED. Duration: 22.2 s, fps: 30, file: v76.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (09:12/09:14/09:18 batches)
Caption: Me and October with my Christmas tree already up 😌🎄 I love this 9 foot tree. It comes with the lights attached and it was super simple to put up! Link here ➡️➡️➡️ https://link.amazon/B0jadaC84
Motion: hip centre x 0.4494-0.7465 (sd 0.1002) — lateral travel hip centre y 0.5091-0.8423 (sd 0.0376) — vertical bounce shoulder-minus-hip vertical -0.4682 to -0.1039 (sd 0.0431) — torso length in frame changes as the torso bends/leans hip width 0.0066-0.3115 (sd 0.0324) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 333 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 222, face detection rate: 0.0,
  pose detection rate: 0.991, hands rate: 0.041.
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
