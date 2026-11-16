# Video 117 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Ifyouknowmeblockorleave | Share: https://www.facebook.com/share/r/18wGPcN9i9/ | Canonical: https://www.facebook.com/reel/2170389513600532
Status: TRACKED. Duration: 8.966667 s, fps: 30, file: v117.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (13:57 batch 3)
Caption: 
Motion: hip centre x 0.3941-0.5555 (sd 0.0371) — lateral travel hip centre y 0.5547-0.7281 (sd 0.0402) — vertical bounce shoulder-minus-hip vertical -0.4219 to -0.3009 (sd 0.0284) — torso length in frame changes as the torso bends/leans hip width 0.2042-0.3023 (sd 0.0179) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 135 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 90, face detection rate: 0.989,
  pose detection rate: 1.0, hands rate: 0.844.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 269 frames, face detected 268/269. Files in backfill-work/fullface/video117/ (v117_face_mesh.csv, v117_face_blendshapes.csv, v117_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
