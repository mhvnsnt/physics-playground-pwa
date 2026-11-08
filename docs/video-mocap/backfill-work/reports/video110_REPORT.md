# Video 110 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: LoviNia | Share: https://www.facebook.com/share/r/18eY2eMKMm/ | Canonical: https://www.facebook.com/reel/2309848346478022
Status: TRACKED. Duration: 9.730998 s, fps: 30, file: v110.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (13:08 batch)
Caption: 
Motion: hip centre x 0.3158-0.5485 (sd 0.0605) — lateral travel hip centre y 0.6795-0.9553 (sd 0.0955) — vertical bounce shoulder-minus-hip vertical -0.423 to -0.1409 (sd 0.0995) — torso length in frame changes as the torso bends/leans hip width 0.0047-0.3724 (sd 0.1058) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 146 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 97, face detection rate: 0.722,
  pose detection rate: 1.0, hands rate: 0.268.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 291 frames, face detected 210/291. Files in backfill-work/fullface/video110/ (v110_face_mesh.csv, v110_face_blendshapes.csv, v110_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
