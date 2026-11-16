# Rebuilt renderer spec v3 — for the 483 multi-person re-render
# (and any future multi-person overlay)

Date: 2026-11-06. Author: pipeline-rebuild coordinator (subagent e8fed059).
Status: SPEC ONLY — the 483 worker re-renders from this spec; nothing is
rendered by this file.

## The fault it fixes (measured by the 483 worker on overlay #5)
Its renderer had NO teleport rejection: the overlay draws **614 joints
that jump > 100 px/frame** between consecutive frames (W4 353, W3 126,
W6 51, W1 47, W2 31, W5 6; worst 422 px, r_wrist f146). That is the
skeleton jumping — the same thing Jay called out on 498. The single-person
pipeline's clean stage drops those joints (ok=0, never drawn). This spec
adds the same cleaning to the multi renderer.

## What stays (already correct in overlay #5)
- Topology: bones ONLY between adjacent joints (shoulder→elbow→wrist,
  hip→knee→ankle, shoulder→hip, hip→hip). No face drawn, no text,
  stable colour per person (W1–W6 + REF).
- One take, no cuts: segments = [(0, 944)].

## What to add — the cleaning (run BEFORE drawing)
1. Import the pipeline's cleaner — do NOT re-implement it:
   `sys.path.insert(0, "~/workspace/video-mocap")`
   `from tracklib_v2 import clean_pose_rows`
   (v3: jump rejection 100 px/frame scaled by H/1920, OneEuro smoothing,
   bone-length check vs segment median, min-run 3 — ok-runs shorter than
   3 frames are pops, never drawn.)
2. Pre-filter by tracker confidence: any joint with `_c < 0.30` is
   treated as missing that frame (blank its _x/_y). Below 0.30 the
   tracker itself says it does not know where the joint is; drawing it
   is a guess. Record how many joints this blanks.
3. Run `clean_pose_rows` ONCE PER PERSON (group `v483_pose_multi.csv`
   by `person_id`, 945 frames each, W=1708, H=932, segments=[(0, 944)]).
   The multi CSV has 17 joints (nose, eyes, ears, shoulders, elbows,
   wrists, hips, knees, ankles); the cleaner handles the missing
   finger/heel/foot joints safely (they stay ok=0). Keep the returned
   `{name}_ok` flags and the smoothed x/y; write the cleaned per-person
   rows back to `v483_pose_multi_clean.csv` (keep the raw file untouched).
4. Draw ONLY joints with ok=1, bones only when BOTH ends are ok, in the
   person's stable colour. No face, no text — unchanged.

## Verification (before reporting it done)
- Count jumps > 100 px/frame among DRAWN joints, per person: must be 0.
  (The 614 teleporting joints must all be gone from the picture.)
- Count drawn joints per person vs before: report how many were dropped.
- Watch CONSECUTIVE frames in motion, not sparse stills: Devil's Kiss
  f90–400 and the hold f690–900. Check the six colours stay on the same
  women through the pile-up (no colour swapping mid-tangle).
- ffprobe the new mp4 (must be 945 frames, 1708×932, 30 fps) and keep
  overlay #5 on disk as the before-reference — do NOT overwrite it.
  Name the new file `overlays/v483_overlay_multi_v3.mp4`.

## What this spec does NOT do
- No re-tracking: the tracking + per-person CSVs are already done and safe.
- No identity changes: person IDs / colours stay as the worker assigned them.
- No face mesh for the pile-up: faces are small/profile/bowed (face 0/945
  genuine in the lead-only track); do not draw inferred face points.
