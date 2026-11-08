# Video 74 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: jaylapage | Share: https://www.facebook.com/share/r/19iVtqCyoD/ | Canonical: https://www.facebook.com/reel/28793932290215020
Status: TRACKED. Duration: 5.0 s, fps: 30, file: v74.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (09:12/09:14/09:18 batches)
Caption: 
Motion: hip centre x 0.2537-0.6468 (sd 0.0993) — lateral travel hip centre y 0.5928-0.737 (sd 0.036) — vertical bounce shoulder-minus-hip vertical -0.3919 to -0.2057 (sd 0.0461) — torso length in frame changes as the torso bends/leans hip width 0.012-0.2603 (sd 0.0647) — stance width in frame WARNING: only 86.7% of sampled frames passed the 0-1 outlier filter — filter before retarget and check for tracker misses / camera moves / other people in frame; single-pose tracker follows one person only Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 75 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 50, face detection rate: 0.76,
  pose detection rate: 0.86, hands rate: 0.36.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 150 frames, face detected 115/150. Files in backfill-work/fullface/video074/ (v074_face_mesh.csv, v074_face_blendshapes.csv, v074_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
