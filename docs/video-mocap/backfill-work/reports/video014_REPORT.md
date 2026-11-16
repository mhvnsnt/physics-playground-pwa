# Video 14 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Tatiana Isa | Share: https://www.facebook.com/share/r/1CPphNAHgJ/ | Canonical: https://www.facebook.com/reel/2398885673980970
Status: TRACKED. Duration: 6.95 s, fps: 26.05, file: v14-tatiana.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Tatiana Isa clip
Caption: Doliooo
Motion: Short 6.9s front-view bounce/dance. Hip centre y 0.535-0.707 (sd 0.034), hip centre x 0.450-0.698 (sd 0.055), hip width 0.013-0.189, shoulder-hip vertical -0.334 to -0.244 (sd 0.024, torso stable). Retarget: short pelvis bounce loop; too short to split, use as one loop.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 91 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 61, face detection rate: 0.557,
  pose detection rate: 1.0, hands rate: 0.557.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 181 frames, face detected 147/181. Files in backfill-work/fullface/video014/ (v014_face_mesh.csv, v014_face_blendshapes.csv, v014_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
