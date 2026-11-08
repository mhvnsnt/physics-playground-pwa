# Video 399 — REPORT (FINAL, 2026-11-05)

Acts-25 lane 2 (sucking/oral, O-series), clip O-3 of 5.
Adults only. Technical notes only, in fill/hold/release language.
No graphic sexual detail. Occlusion never filled in; not-visible recorded, never invented.
No cm, no mass from pixels, no tongue column invented.

## FACE BLURRED IN SOURCE — read this first
The lead's face is covered by a heavy blur in the source video throughout
the tracked window (verified visually at local frames 300, 900, 1500,
2000). The face landmarker ran correctly and detected a face in only
1 of 2100 frames (f1733). This is a property of the source, not a tracker
failure. Face mesh / blendshapes / eyes-lips are therefore essentially
absent for this clip; nothing was invented to fill them. Pose, hands and
body parameters are complete. No other oral segment of this source has
an unblurred face (S1 setup: faces blurred there too; S3 is a different
act).

## Source (verified-model page, public free video)
- Canonical video page (as returned by Pornhub platform search listing, then
  verified by yt-dlp metadata): https://www.pornhub.com/view_video.php?viewkey=68c5ed056a97f
- Title (source page): "She really didn't stop her phone call while blowing me and
  getting fucked? | Amateur From a Loving C"
- Uploader (source page `uploader` field): MilaMuse.
  Page categories include Blowjob, Verified Amateurs, Verified Couples.
  Creator is recorded as the page-stated uploader only.
- Duplicate check: viewkey 68c5ed056a97f absent from
  `~/workspace/mocap-library/MASTER-INDEX.json` and from all existing
  `video*` folders. Number 399 is the lane-2 claim (397–401).

## Download (pinned route: `python3 -m yt_dlp`)
- Full source file: `v399_source_1080p.mp4` — 317,183,217 B, H.264 1920x1080,
  30 fps, 625.40 s, SHA-256 `3114f5e6d29f24f0deb3d4f6705f8535734a1253c28ae8768d430d4f403b15a9`.
  (Metadata duration was 622 s; the file on disk is 625.40 s — file value used.)
- Download notes (recorded honestly): direct mp4 formats failed per-request
  (HTTP 474 on 240p, 480p and 1080p, every attempt). The default (HLS) path
  downloaded in fragments with retries and succeeded in retry-loop v2
  round 2 (317,183,217 B).
- Source carries baked-in watermarks (top-right, alternating "1GO" / "MUSE"
  promo graphics) and a "DRAGON MONEY" cushion in frame. Noted, not removed.
  The source also has face-blur on the male partner in the wide shots.

## Segment map (ffmpeg scene detection, gt(scene,0.35), on the full source)
- Cuts (pts_time): 7.133, 96.166, 221.766, 318.499, 445.166, 533.899.
- Segments: S0 0–7.1 s (intro); S1 7.1–96.2 s (couch talk / phone-call
  setup, wide); S2 96.2–221.8 s (oral close-up, lead holding a phone to
  her ear); S3 221.8–318.5 s (different act — NOT this lane's act,
  not tracked); S4 318.5–445.2 s; S5 445.2–533.9 s; S6 533.9–625.4 s.
- Contact-sheet review (frames every 30 s, viewed): S1 wide couch shots
  (35/65 s) are setup, not the act; S2 frames at 125/155/185 s show the
  oral close-up with the phone held, face in profile/downcast, hand
  visible; S3 frames at 245/305 s show a different act (lead on all
  fours, partner behind) — excluded from this number.
- Tracked clip (this video number): source 110.0–180.0 s (70 s, inside S2,
  no cuts inside), chosen for the sustained oral close-up with the phone
  held throughout (frames at 125/155/185 s).
  - Tracked file: `v399.mp4` — H.264 1920x1080, 30 fps, 70.03 s,
    SHA-256 `f7909358df007064c1292a4c3fcaf440aa4a6dad798b6c14360433c9681c5195`.
    Cut with ffmpeg `-ss 110 -t 70 -r 30` from the source file; audio kept.
  - NOT tracked in this number: S0, S1, S3–S6. They are separate segment
    units, owed if ever wanted; nothing from them is claimed here.
  - Face note: the lead's face is in profile/downcast for most of this
    window, so face-mesh coverage is expected to be lower than video 397's
    83.3% — the tracker output, not a guess, decides the number.

## Tracks (finished — tracker exit 0, 2026-11-05 ~08:33 UTC; 2100 frames @ 30 fps)
- Pose, 33 landmarks: 2092/2100 (99.6%)
- Face mesh, 478 landmarks: 1/2100 — face blurred in source (see above).
- Face blendshapes, 52 categories: 1/2100 — no tongue category in tracker output.
- Eyes/lips derived table: 1/2100
- Hands, 2x21: 2101/2100 frames with at least one hand (1870 two-hand,
  231 one-hand) — the strong channel for this clip.
- Silhouette + body parameters: 2101 rows
- Tracker: video399/track399.py (adapted from video380/track380.py),
  venv mediapipe, LD_LIBRARY_PATH=~/workspace/video-mocap/lib.

## Face numbers (NOT peaks — all values below are from the single detected
## face frame f1733 and are listed only so the record is complete)
- jawOpen 0.1662; mouthPucker 0.2701; eyeBlinkLeft 0.0137;
  eyeBlinkRight 0.0633; mouthSmileLeft 0.0; mouthSmileRight 0.0;
  browInnerUp 0.003; cheekPuff 0.0003.
- Derived eyes/lips at f1733: jaw_open 0.0078; mouth_open_ratio 0.1885;
  eye_open_l 0.7878; eye_open_r 0.7215.
- No jawOpen rhythm could be computed (null — 1 detected frame).

## Rhythm and hold/release timing (fill/hold/release language; pose-based channels)
- Head-bob (pose nose_y): 27 rises, median period 0.83 s, spread
  0.07–19.23 s (irregular, no stable metronome).
- Torso lean median 123.7 deg, range −180 to 180 deg.
- Blink rises over 0.5: left 0, right 0 (no face data — see above).
- Hands are the usable timing channel here: two-hand frames 1870/2100
  (89%), lead hand holding the phone throughout.

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (normalised units, never cm):
  hip median 0.7828, IQR 0.013, n=2092; waist 0.5922 / 0.1292, n=2092;
  shoulder 0.3823 / 0.151, n=2092; chest 0.5771 / 0.0406, n=2092.

## Overlay video + peak stills
- `overlays/v399_overlay.mp4` + representative stills at local frames
  300, 900, 1500, 1733, 2000 (NOT face-peak frames — no face peaks exist
  for this clip; f1733 is the single face-detected frame).

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements.
  No ARKit/Rokoko claims. No tongue column invented. Nothing pushed,
  nothing landed, no live file touched.
