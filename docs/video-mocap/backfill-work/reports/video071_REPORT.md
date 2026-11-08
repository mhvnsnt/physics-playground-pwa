# Video 71 — backfill report (compiled 2026-11-04, corrected match by video number)

Owner: Bounce Back Body | Share: https://www.facebook.com/share/r/183frjCBah/ | Canonical: https://www.facebook.com/reel/1453764726896775
Status: TRACKED. Duration: 62.785011 s, fps: 30, file: v71.mp4.


## Content (from the original motion-notes record for this video number — nothing invented here)
Label: Video Physics Motion Study (09:12/09:14/09:18 batches)
Caption: It’s Monday! Let’s Work! 

All gas no EXCUSES! 

Day 1 is TODAY. Auntie With The Abs — let's work.

DAY 1: Weighted Core + Stability
3 sets of each. Rest 45–60 seconds between sets. Controlled reps, brace your core the whole time.

• Weighted standing marches — 20 alternating
• Sit-up to dumbbell press — 15–20
• Weighted crunches — 20–25
• Plank to press — 15–20
• Dumbbell oblique raises — 15–20 each side
• Weighted dead bugs — 15 each side
• Hollow hold — 20–45 seconds

Day 1 eats (from the meal plan):
Breakfast: 2 eggs + egg whites, turkey sausage, spinach, peppers, berries

Strong core. Fed body. We ain't starving for abs — we building them.

Auntie With The Abs is $5, instant download — 4 core days (Mon, Tue, Thu, Sat) + the full 7-day high-protein meal plan. Grab yours:

 #fypシ #explorepage #abs #mealplanning #coreworkout
Motion: hip centre x 0.185-0.7567 (sd 0.0995) — lateral travel hip centre y 0.4906-0.8866 (sd 0.1188) — vertical bounce shoulder-minus-hip vertical -0.378 to 0.095 (sd 0.1083) — torso length in frame changes as the torso bends/leans hip width 0.0003-0.3165 (sd 0.0566) — stance width in frame Jiggle note: hip-centre oscillation only — skeleton joints do NOT measure soft-tissue jiggle in mm; drive butt/thigh jiggle chains from hip-centre oscillation with lag/settle on retarget. Retarget: 2D-proxy, rotations for spine/chest/neck/head and leg bones, location only for hips/root, baked, labelled RETARGETED; arm bones are NOT driven in these clips because the pose CSVs have no elbow/wrist columns (see track.py keys) — arms stay near rest pose unless a later full-landmark re-track is done.

## Tracks on disk (existing, untouched by this backfill unless noted below)
- Body pose CSV: 942 data rows (original pass, sampled every 2nd frame).
- Face / eye / lip / hands / body-params: sampled every 3rd frame (~10 fps, max 640 px wide)
  from the back-catalog pass, with a summary JSON in face-mocap/.
  Sampled frames: 628, face detection rate: 0.0,
  pose detection rate: 0.998, hands rate: 0.689.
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
