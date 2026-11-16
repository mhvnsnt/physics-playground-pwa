# Video 90 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Ke� | Share: https://www.facebook.com/share/r/1DVXD1391g/ | Canonical: https://www.facebook.com/reel/2179604859634338
Status: TRACKED. Duration: 57.352993 s, fps: 30, file: v90.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (09:12/09:14/09:18 batches)
Caption: Cook Some Pork Chops With Me 😋🔥🍛My Way!
•
•
•
#porkchops  #dinnerideas #cookingwithkeke  #fyp  #foodie #pork  #greenbeans
Motion: hip centre x 0.0427-0.8028 (sd 0.137) — lateral travel hip centre y 0.1771-0.9877 (sd 0.2167) — vertical bounce shoulder-minus-hip vertical -0.4083 to 0.0962 (sd 0.1527) — torso length in frame changes as the torso bends/leans hip width 0.0001-0.3064 (sd 0.1071) — stance width in frame WARNING: only 25.5% of sampled frames passed the 0-1 outlier filter — filter before retarget and check for tracker misses / camera moves / other people in frame; single-pose tracker follows one person only Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 860 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 574, face detection rate: 0.003,
  pose detection rate: 0.293, hands rate: 0.101.
- Face class: PARTIAL face (>0%, <50%). THIN POSE (<70% sampled detection — detector-limited, not re-run).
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
