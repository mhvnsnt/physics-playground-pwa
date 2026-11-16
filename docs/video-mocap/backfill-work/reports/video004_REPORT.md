# Video 4 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Step From Anywhere | Share: https://www.facebook.com/share/r/1EwxRRGK57/ | Canonical: https://www.facebook.com/reel/1488115353190514
Status: TRACKED. Duration: 20.0 s, fps: 30, file: group-dance-step.mp4.
NOTE: the master index entry for this video carries a different share/canonical link; the values above come from the original motion-notes record matched by video number, and the index mismatch is flagged for correction, not silently copied.

## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Group dance jiggle and glute, step routines
Caption: Our BEGINNER step routines are here! Comment 'Beginner' to start our BEGINNER virtual ONLINE Step Subscription you can be a PRO from your home!
Motion: Group step class, many dancers on step platforms, camera tracks the front row. Single-pose tracker follows the nearest/front dancer only — group members are NOT separately tracked, so this is a lead-dancer track, not a group mocap set. Hip centre y 0.337-0.492 (sd 0.029, step up/down), hip centre x 0.521-0.974 (camera pan + step travel, not just body sway), shoulder-hip vertical -0.146 to -0.095 (sd 0.009, torso stable). Retarget: step up/down, knee lift, hip bounce on beat; contact = feet on step platform, alternating.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: present (descriptive filename, see face-mocap-index.md) data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 200, face detection rate: 0.0,
  pose detection rate: 0.985, hands rate: 0.075.
- Face class: NO face frames (face not visible in sampled frames — not a missing file).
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
