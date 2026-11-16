# Video 401 — REPORT (FINAL, 2026-11-05)

Acts-25 lane 2 (sucking/oral, O-series), clip O-5 of 5.
Adults only. Technical notes only, in fill/hold/release language.
No graphic sexual detail. Occlusion never filled in; not-visible recorded, never invented.
No cm, no mass from pixels, no tongue column invented.

## Source (verified-model page, public free video)
- Canonical video page (as returned by Pornhub platform search listing, then
  verified by yt-dlp metadata): https://www.pornhub.com/view_video.php?viewkey=6ad860c54f0dd
- Title (source page): "Candi Luciani Sloppy POV Blowjob Kneeling for a Big White Cock with Kris Baumer"
- Uploader (source page `uploader` field): Kris Baumer (`uploader_id`: /pornstar/kris-baumer).
  Page categories include Blowjob, POV, Pornstar, Verified Models.
  Creator is recorded as the page-stated uploader only; Candi Luciani is
  named in the title as performer, not claimed as uploader.
- Duplicate check: viewkey 6ad860c54f0dd absent from
  `~/workspace/mocap-library/MASTER-INDEX.json` and from all existing
  `video*` folders. Number 401 is the lane-2 claim (397–401).

## Download (pinned route: `python3 -m yt_dlp`)
- Full source file: `v401_source_1080p.mp4` — 181,610,792 B, H.264 1920x1080,
  30 fps, 185.00 s, SHA-256 `96d5b4be5de0772f76ff6019dc7f066bb69727d7dbf6d30dc6264c67bc47471f`.
  (Metadata duration was 181 s; the file on disk is 185.00 s — file value used.)
- Download notes (recorded honestly): direct mp4 formats failed per-request
  ("Requested format is not available", HTTP 474, redirection, no-title).
  The default (HLS) path downloaded in fragments with retries; one attempt
  reached ~171/173 MB then HTTP 474, a resume stalled at fragment 8/22,
  and the partial was discarded for a clean retry. The retry loop v2 then
  downloaded the full file in round 1 (181,610,792 B).
- Source carries baked-in watermarks (top: "ASIAXXXTOUR | EUROXXXTOUR";
  bottom-left: "AX" logo). Noted, not removed.

## Segment map (ffmpeg scene detection, gt(scene,0.35), on the full source)
- Cuts (pts_time): 3.166, 103.832667. No other cuts above threshold.
- Segments: S0 0–3.2 s (intro); S1 3.2–103.8 s; S2 103.8–185.0 s.
- Contact-sheet review (frames every 15 s, viewed):
  - 20/35/50/80/95 s (S1, kneeling close-up): female lead kneeling,
    face visible (downcast, and looking up at camera at 50 s), one hand
    visible, male partner mostly out of frame.
  - 65 s (S1): framing/posture change within the same take (seated wide,
    lead's face partly out of frame at the top edge) — a camera/posture
    change inside S1, NOT a detector cut above 0.35. Recorded, not tracked.
  - 110/140/170 s (S2, wide side shot): lead kneeling, standing partner,
    full body visible, face in profile, hand visible.
- Tracked clip (this video number): source 10.0–55.0 s (45 s, inside S1,
  kneeling close-up, no cuts inside), chosen for sustained face + hand
  visibility (frames at 20/35/50 s).
  - Tracked file: `v401.mp4` — H.264 1920x1080, 30 fps, 45.03 s,
    SHA-256 `17a6a84587ccf9096a220214a29d886714fbb6888360b7a3ddd9c8a830fca327`.
    Cut with ffmpeg `-ss 10 -t 45 -r 30` from the source file; audio kept.
  - NOT tracked in this number: S0, the rest of S1 (55.0–103.8 s, including
    the ~60 s framing change), and S2. They are separate segment units,
    owed if ever wanted; nothing from them is claimed here.

## Tracks (finished — tracker exit 0, 2026-11-05 ~08:04 UTC; 1350 frames @ 30 fps)
- Pose, 33 landmarks: 1334/1350 (98.8%)
- Face mesh, 478 landmarks: 742/1350 (55.0%) — lower than video 397's
  83.3%: the lead's face is downcast/profile for much of this window.
  Gaps are occlusion, never filled.
- Face blendshapes, 52 categories: 742/1350 — no tongue category in tracker output.
- Eyes/lips derived table: 742/1350
- Hands, 2x21: 1092/1350 frames with at least one hand (259 two-hand,
  833 one-hand)
- Silhouette + body parameters: 1351 rows
- Tracker: video401/track401.py (adapted from video380/track380.py),
  venv mediapipe, LD_LIBRARY_PATH=~/workspace/video-mocap/lib.

## Face numbers (detected frames only; local frame numbers)
- mouthPucker 0.9979 @ f697; jawOpen 0.8519 @ f1220; browInnerUp 0.947 @ f618.
- mouthSmileRight 0.9105 @ f1267; mouthSmileLeft 0.9257 @ f1267.
- eyeBlinkRight 0.8871 @ f223; eyeBlinkLeft 0.8607 @ f981.
- cheekPuff 0.0027 (dead channel, not a real reading).
- Derived eyes/lips: jaw_open 0.0589 @ f1229; mouth_open_ratio 1.0545 @ f1229;
  eye_open_l 0.8081 @ f1129; eye_open_r 0.9712 @ f215.
- `lip_pucker_ratio` max (2282.393 @ f530) is a degenerate
  divide-by-near-zero artefact and is NOT quoted as a peak.

## Rhythm and hold/release timing (fill/hold/release language)
- jawOpen: 13 rises, median period 1.57 s, spread 0.57–7.57 s (irregular,
  no stable metronome; slower and more spread than video 397's 40 rises
  at 1.23 s median).
- Head-bob (pose nose_y): 39 rises, median period 0.33 s — the
  short-period cluster (0.07–0.1 s) reads as nose-landmark jitter in
  this close-up framing, not a real bob rhythm; reported as measured.
- Torso lean median −175.1 deg (prone orientation), range −180 to 180 deg.
- Blink rises over 0.5: left 33, right 21.

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (normalised units, never cm):
  hip median 0.3271, IQR 0.1651, n=1331; waist 0.3125 / 0.0777, n=1334;
  shoulder 0.2948 / 0.0542, n=1333; chest 0.312 / 0.0776, n=1333.

## Overlay video + peak stills
- `overlays/v401_overlay.mp4` + peak stills at local frames 223
  (eyeBlinkRight), 618 (browInnerUp), 697 (mouthPucker), 1220 (jawOpen),
  1267 (mouthSmile).

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements.
  No ARKit/Rokoko claims. No tongue column invented. Nothing pushed,
  nothing landed, no live file touched.
