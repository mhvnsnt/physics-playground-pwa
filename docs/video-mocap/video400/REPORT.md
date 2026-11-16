# Video 400 — REPORT (FINAL, 2026-11-05)

Acts-25 lane 2 (sucking/oral, O-series), clip O-4 of 5.
Adults only. Technical notes only, in fill/hold/release language.
No graphic sexual detail. Occlusion never filled in; not-visible recorded, never invented.
No cm, no mass from pixels, no tongue column invented.

## FACE OCCLUDED IN SOURCE — read this first
The partner's tattooed hand covers the lead's forehead/eyes/nose
throughout the tracked window (verified visually at local frames 300,
900, 1500, 2000). Her face is also in strict profile. The face
landmarker ran correctly and detected a face in 0 of 2100 frames.
This is occlusion in the source, not a tracker failure. Face mesh /
blendshapes / eyes-lips are therefore absent for this clip; nothing
was invented to fill them. Pose, hands and body parameters are complete.

## Tracker interruptions (recorded honestly)
1. 2026-11-05 ~09:15 UTC: the queue script was killed by SIGTERM at
   frame 1680/2100 and the tracker died with it (no CSVs — the tracker
   only writes them at the end).
2. ~09:25 UTC: the restarted tracker stopped at frame 256 with an
   OpenCV ffmpeg stream timeout (44.4 s) and wrote partial CSVs
   (257 rows). The first run had passed frame 256 fine, so this reads
   as a transient decode stall under load, not a file fault.
3. Restart 2 completed the full 2100-frame run (exit 0).

## Source (verified-model page, public free video)
- Canonical video page (as returned by Pornhub platform search listing, then
  verified by yt-dlp metadata): https://www.pornhub.com/view_video.php?viewkey=68ad11a28c968
- Title (source page): "CRAZY NIGHT: SQUIRT, DEEP BLOWJOB AND HOT CREAMPIE IN HER PUSSY STANDING | REAL COUPLE"
- Uploader (source page `uploader` field): MilaMuse.
  Page categories include Creampie, Female Orgasm, Squirt, Verified Amateurs,
  Verified Couples. Tags include blowjob, deepthroat.
  Creator is recorded as the page-stated uploader only.
- Duplicate check: viewkey 68ad11a28c968 absent from
  `~/workspace/mocap-library/MASTER-INDEX.json` and from all existing
  `video*` folders. Number 400 is the lane-2 claim (397–401).

## Download (pinned route: `python3 -m yt_dlp`)
- Full source file: `v400_source_1080p.mp4` — 264,358,130 B, H.264 1920x1080,
  30 fps, 701.79 s, SHA-256 `c7a630d597ee3402b5a46be98ebfeed7e6be66d7239f2325e0ee2f0b321745df`.
  (Metadata duration was 692 s; the file on disk is 701.79 s — file value used.)
- Download notes (recorded honestly): direct mp4 formats failed per-request
  (redirection on page fetch). The default (HLS) path downloaded in fragments
  with retries and succeeded in retry-loop v3 round 3, resumed from the
  40 MB partial at fragment 27/174.
- Source carries baked-in watermarks (top-right, alternating "1GO" / "MUSE"
  promo graphics) and an English subtitle line in some frames. Noted, not removed.

## Segment map (ffmpeg scene detection, gt(scene,0.35), on the full source)
- Cuts (pts_time): 7.099, 12.799, 14.999, 28.099, 36.133, 47.899, 50.933,
  59.566, 61.533, 175.066, 214.933, 336.366, 517.766, 658.666.
- Segments: S0 0–7.1 s (intro); S1–S8 7.1–61.5 s (short intro/montage cuts);
  S9 61.5–175.1 s (kitchen-table setup/teasing, NOT the act); S10 175.1–214.9 s
  (footjob framing, NOT this lane's act); S11 214.9–336.4 s (different act,
  NOT this lane's act); S12 336.4–517.8 s (ORAL — lead kneeling, partner
  standing, partner's hand on her head, face in profile, her hand on his leg);
  S13 517.8–658.7 s (different act, NOT this lane's act); S14 658.7–701.8 s
  (different act close-up, NOT this lane's act).
- Contact-sheet review (frames every 30 s, viewed): S9 frames at 65/95/125/155 s
  show the table setup; S10 at 185 s and S11 at 245 s show other acts;
  S12 frames at 365/395/425/455/485 s show the sustained oral close-up;
  S13 at 545/605 s and S14 at 665/695 s show other acts.
- Tracked clip (this video number): source 360.0–430.0 s (70 s, inside S12,
  no cuts inside), chosen for the sustained oral close-up (frames at
  365/395/425 s).
  - Tracked file: `v400.mp4` — H.264 1920x1080, 30 fps, 70.03 s,
    SHA-256 `86faede0b81aaddb8b86d854a39672cd3e4d5f3db4950e9a7c0e9297121fd8bf`.
    Cut with ffmpeg `-ss 360 -t 70 -r 30` from the source file; audio kept.
  - NOT tracked in this number: S0–S11, S13, S14. They are separate segment
    units, owed if ever wanted; nothing from them is claimed here.
  - Face note: the lead's face is in profile for most of this window, so
    face-mesh coverage is expected to be lower than video 397's 83.3% —
    the tracker output, not a guess, decides the number.

## Tracks (finished — tracker exit 0 on restart 2, 2026-11-05 ~09:45 UTC; 2100 frames @ 30 fps)
- Pose, 33 landmarks: 2037/2100 (97.0%)
- Face mesh, 478 landmarks: 0/2100 — face occluded in source (see above).
- Face blendshapes, 52 categories: 0/2100 — no tongue category in tracker output.
- Eyes/lips derived table: 0/2100
- Hands, 2x21: 1872/2100 frames with at least one hand (1 two-hand,
  1871 one-hand)
- Silhouette + body parameters: 2101 rows
- Tracker: video400/track400.py (adapted from video380/track380.py),
  venv mediapipe, LD_LIBRARY_PATH=~/workspace/video-mocap/lib.

## Face numbers
- NONE — no face was detected in any frame (0/2100). All peak values
  are null. No jawOpen rhythm could be computed (null).

## Rhythm and hold/release timing (fill/hold/release language; pose-based channels)
- Head-bob (pose nose_y): 30 rises, median period 0.37 s — the
  short-period cluster (0.07–0.2 s) reads as nose-landmark jitter in
  this framing, not a real bob rhythm; reported as measured.
- Torso lean median −175.1 deg (prone orientation), range −180 to 180 deg.
- Blink rises over 0.5: left 0, right 0 (no face data — see above).
- Hands are the usable timing channel here: one-hand frames 1871/2100
  (89%), lead hand on the partner's leg throughout.

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (normalised units, never cm):
  hip median 0.376, IQR 0.0672, n=1996; waist 0.3656 / 0.0666, n=2037;
  shoulder 0.275 / 0.1776, n=2029; chest 0.3187 / 0.149, n=2037.

## Overlay video + peak stills
- `overlays/v400_overlay.mp4` + representative stills at local frames
  300, 600, 900, 1500, 2000 (NOT face-peak frames — no face peaks exist
  for this clip).

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements.
  No ARKit/Rokoko claims. No tongue column invented. Nothing pushed,
  nothing landed, no live file touched.
- Tracker-log quirk: per-frame log lines can read pose=True on frames
  where the CSV records detected=0 (e.g. frame 900); the CSV is
  authoritative.
