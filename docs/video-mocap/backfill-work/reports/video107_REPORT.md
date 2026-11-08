# Video 107 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Scoobynero | Share: https://www.facebook.com/reel/995716220232161/?mibextid=9drbnH&s=yWDuG2&fs=e | Canonical: https://www.facebook.com/reel/995716220232161
Status: TRACKED. Duration: 54.416667 s, fps: 24, file: v107.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (13:08 batch)
Caption: Meat wey you steal dey sweet pass the one wey dem give you.
Motion: hip centre x 0.0603-0.9745 (sd 0.1518) — lateral travel hip centre y 0.342-0.9987 (sd 0.1006) — vertical bounce shoulder-minus-hip vertical -0.4303 to 0.2151 (sd 0.0895) — torso length in frame changes as the torso bends/leans hip width 0.0001-0.3802 (sd 0.0724) — stance width in frame WARNING: only 73.5% of sampled frames passed the 0-1 outlier filter — filter before retarget and check for tracker misses / camera moves / other people in frame; single-pose tracker follows one person only Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 653 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 436, face detection rate: 0.138,
  pose detection rate: 0.771, hands rate: 0.11.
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
