# Video 92 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: hearteyesfordez | Share: https://www.facebook.com/share/r/1DjcP48isj/ | Canonical: https://www.facebook.com/reel/1363477589284678
Status: TRACKED. Duration: 5.006676 s, fps: 30, file: v92.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (09:12/09:14/09:18 batches)
Caption: 
Motion: hip centre x 0.2439-0.43 (sd 0.0419) — lateral travel hip centre y 0.5243-0.5768 (sd 0.0165) — vertical bounce shoulder-minus-hip vertical -0.2261 to -0.2127 (sd 0.0036) — torso length in frame changes as the torso bends/leans hip width 0.1436-0.1591 (sd 0.0036) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 75 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 50, face detection rate: 0.7,
  pose detection rate: 1.0, hands rate: 1.0.
- Face class: FULL face (>=50% sampled frames).
- Face file in the sampled pass is a DERIVED table (blink, gaze, brow, jaw, pucker) — it does
  NOT contain the 478-landmark face mesh or the 52 blendshape categories. Full-frame mesh +
  blendshapes were added in this backfill ONLY for the 30 face-rich videos (face rate >=50%);
  this video IS in that set.

## Honesty rules carried forward
- All values are MediaPipe-derived 2D estimates, NOT ARKit/Rokoko/face-suit, NOT cm, NOT 3D depth.
- Widths are normalised/pixel units only; circumferences are pi x width proxies, NOT tape measures.
- Jiggle figures are detrended-motion PROXIES, NOT measured tissue displacement.
- No values are filled in where a part is not visible. No tongue channel exists in these tracks;
  a tongue layer would need a tongueOut-capable tracker or hand-authored motion, never faked.
- No retarget is claimed from these CSVs; they are tracking data, not playable clips.

## Backfill full-frame face addition (2026-11-04)
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 150 frames, face detected 98/150. Files in backfill-work/fullface/video092/ (v092_face_mesh.csv, v092_face_blendshapes.csv, v092_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
