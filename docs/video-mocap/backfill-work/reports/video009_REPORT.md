# Video 9 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Calypso Hampton | Share: https://www.facebook.com/share/r/19aZbZB4Uc/ | Canonical: https://www.facebook.com/reel/1882834913126504
Status: TRACKED. Duration: 18.07 s, fps: 30, file: v09-calypso-hampton.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Calypso Hampton clip
Caption: 
Motion: Front view, standing dance/bounce. Hip centre y 0.672-0.813 (sd 0.022), hip centre x 0.539-0.630 (sd 0.015, narrow lateral travel — bounce is mostly vertical), hip width 0.197-0.309 (sd 0.027, wide stance), shoulder-hip vertical -0.448 to -0.289 (sd 0.024). Retarget: pelvis vertical bounce + thigh jiggle lag; cleanest vertical-bounce reference after video 2.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 271 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 181, face detection rate: 0.58,
  pose detection rate: 1.0, hands rate: 0.972.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 542 frames, face detected 279/542. Files in backfill-work/fullface/video009/ (v009_face_mesh.csv, v009_face_blendshapes.csv, v009_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
