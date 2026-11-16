# Video 3 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Calypsodreamsss | Share: https://www.facebook.com/share/r/1A2kjqtFeP/ | Canonical: https://www.facebook.com/reel/1771480213931507
Status: TRACKED. Duration: 8.64 s, fps: 30, file: mocap-jiggle-calypso.mp4.
NOTE: the master index entry for this video carries a different share/canonical link; the values above come from the original motion-notes record matched by video number, and the index mismatch is flagged for correction, not silently copied.

## Content (from the original motion-notes record for this video number — nothing invented here)
Label: More mocap / jiggle
Caption: 
Motion: Indoor, front view, upper-body dance with hip bounce. Pose detection 98.5%; a few frames show landmark outliers (hip_cy up to 2.138, hip_cx up to 3.470) — those are tracker misses on close-up frames, NOT real positions, and must be filtered (clamp to 0-1, drop frames with hip outside frame) before retarget. Clean range hip centre y ~0.71-0.81, shoulder-hip vertical -0.612 to -0.214 (sd 0.108, arm/upper-body movement). Retarget: pelvis bounce + arm dance, filter outliers first.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: present (descriptive filename, see face-mocap-index.md) data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 87, face detection rate: 0.874,
  pose detection rate: 0.989, hands rate: 0.621.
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
Full-frame face mesh (478) + 52 blendshapes + eyes/lips at 640 px: 259 frames, face detected 232/259. Files in backfill-work/fullface/video003/ (v003_face_mesh.csv, v003_face_blendshapes.csv, v003_eyes_lips.csv). Existing sampled tracks were NOT deleted. No tongue channel exists in these tracks.
