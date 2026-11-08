# Video 53 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Twerk for life  mama Africa | Share: https://www.facebook.com/share/v/1C8akqX2PP/ | Canonical: https://www.facebook.com/reel/1545159307061302
Status: TRACKED. Duration: 11.633333 s, fps: 30, file: v53.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (15-58 batch)
Caption: 😩😩😩
Motion: hip centre x 0.5484-0.67 (sd 0.0359) — lateral travel hip centre y 0.6242-0.8218 (sd 0.0485) — vertical bounce shoulder-minus-hip vertical -0.544 to -0.3434 (sd 0.0469) — torso length in frame changes as the torso bends/leans hip width 0.2145-0.3067 (sd 0.0208) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 175 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 117, face detection rate: 0.983,
  pose detection rate: 1.0, hands rate: 0.957.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 349 frames, face detected 347/349. Files in backfill-work/fullface/video053/ (v053_face_mesh.csv, v053_face_blendshapes.csv, v053_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
