# Video 397 — REPORT (TRACKED, 2026-11-05)

Acts-25 lane 2 (sucking/oral, O-series), clip O-1 of 5.
Adults only. Technical notes only, in fill/hold/release language.
No graphic sexual detail. Occlusion never filled in; not-visible recorded, never invented.
No cm, no mass from pixels, no tongue column invented.

## Source (verified-model page, public free video)
- Canonical video page (as returned by Pornhub platform search listing, then
  verified by yt-dlp metadata): https://www.pornhub.com/view_video.php?viewkey=69cad5cce0494
- Title (source page): "The most Sensual Sloppy Blowjob from my incredibly beautiful girlfriend | Real Couple"
- Uploader (source page `uploader` field): MilaMuse (`uploader_id`: milamuse).
  Page categories include Blowjob, Deepthroat, POV, Verified Amateurs.
  Creator is named ONLY because the source page states it.
- Duplicate check: viewkey 69cad5cce0494 absent from
  `~/workspace/mocap-library/MASTER-INDEX.json` (376 entries, max video 375)
  and from all existing `video*` folders. Number 397 is the lane-2 claim
  (397–401); 392–396 were already claimed by lane 5 at claim time.

## Download (pinned route: `python3 -m yt_dlp`)
- Full source file: `v397_240.mp4` — 35,115,003 B, H.264 426x240, 45 fps,
  588.19 s, SHA-256 `68720a5cbc35112868120d78a5fff70d63d0a2a56b41a8e3e9e25c16fad616af`.
- Download notes (recorded honestly): 720p/480p formats were listed by
  `--list-formats` but their downloads failed per-request with
  `HTTP Error 474: Client Error`, `SSL: CERTIFICATE_VERIFY_FAILED` on the
  CDN host, and once `Unable to extract title`. 240p succeeded on retry
  (with `--no-check-certificate` for the CDN host). The tracked clip is
  therefore 240p source resolution — face/pose numbers below are at 240p.
- Source carries a baked-in third-party watermark (top-right, "1win crypto
  casino #1") and a short non-person ad bumper at the start (frame at 5 s).
  Both are source artefacts, noted, not removed.

## Segment map (ffmpeg scene detection, gt(scene,0.35), on the full source)
- Cuts (pts_time): 358.688889, 492.155556. No other cuts above threshold.
- Segments: S0 0–358.7 s; S1 358.7–492.2 s; S2 492.2–588.2 s.
- Contact-sheet review (frames every 30 s, viewed):
  - 5 s: non-person ad bumper (kept and labelled, per segment rule).
  - 35 s / 65 s: wide bedroom shot, couple, not the oral close-up.
  - 95 s–575 s: one continuous oral close-up take across the framing
    changes at the two cuts; female lead, face visible in most frames
    (downcast/profile at times, head-down with hair occlusion at 545 s),
    one hand visible, male partner mostly out of frame (torso only).
    Lead-subject-only tracking (single-pose tracker); group averaging never done.
- Tracked clip (this video number): source S1 sub-window 360.0–435.0 s
  (75 s, inside S1, no cuts inside), chosen for sustained face visibility
  (frames at 365/395/425 s: face frontal, hand visible).
  - Tracked file: `v397.mp4` — H.264 426x240, 30 fps, 75.07 s,
    SHA-256 `0a3d49f4ec604fcc376f8cf95d2404af4b70a15868177e9de53675aa8c216b91`.
    Cut with ffmpeg `-ss 360 -t 75 -r 30` from the source file; audio kept.
  - NOT tracked in this number: S0, the rest of S1 (435.0–492.2 s), S2,
    and the ad bumper. They are separate segment units, owed if ever wanted;
    nothing from them is claimed here.

## Tracks (2252 rows, every frame, 30 fps)
- Pose, 33 landmarks: **2252/2252**
- Face mesh, 478 landmarks: **1876/2252** (83.3%; gaps are head-down / hair
  occlusion, never filled)
- Face blendshapes, 52 categories: **1876/2252** — no tongue category in tracker output.
- Eyes/lips derived table: **1876/2252**
- Hands, 2x21: **2252/2252** (2196 two-hand frames = lead hand + partner
  hand where both are visible; 56 one-hand). Hands are counted as visible,
  not attributed both to the lead.
- Silhouette + body parameters: **2252 rows**
- Tracker: video397/track397.py (adapted from video380/track380.py),
  venv mediapipe, LD_LIBRARY_PATH=~/workspace/video-mocap/lib.
- Overlay: `overlays/v397_overlay.mp4` (2252 frames, pose + face mesh +
  hand dots) + peak stills `overlays/v397_overlay_f0019.png`,
  `v397_overlay_f0200.png`, `v397_overlay_f1087.png`,
  `v397_overlay_f1240.png`, `v397_overlay_f1607.png`.

## Face numbers (blendshape maxima, detected frames only, 0.0–1.0; local frames)
- mouthPucker **0.9992 @ f19** (opening, near maximum)
- jawOpen **0.7751 @ f1607**; browInnerUp **0.9756 @ f1087**
- mouthSmileLeft 0.7399 @ f199; mouthSmileRight 0.8457 @ f200
- eyeBlinkLeft 0.8866 @ f1449; eyeBlinkRight 0.9534 @ f1240
  (blink rises over 0.5: left 42, right 30)
- cheekPuff max 0.0052 — the known dead channel, NOT a real reading.
- Derived eyes/lips: jaw_open 0.0789 @ f2073; mouth_open_ratio 1.4034 @ f2073;
  eye_open_l 0.827 @ f1729; eye_open_r 0.9407 @ f912.
  lip_pucker_ratio max is a degenerate divide-by-near-zero artefact
  (mouth height ~0 at f2120) and is NOT quoted as a peak.

## Rhythm / timing (fill/hold/release language only)
- jawOpen rises: 40, median period **1.23 s**, spread 0.07–8.17 s —
  irregular, no stable metronome; hold phases vary, release is not periodic.
- Head-bob (pose nose_y): 35 rises, median period **1.13 s**.
- Torso lean: median 169.6 deg (prone orientation), range 82.3–179.3 deg.
- Hand timing: hands visible in all 2252 frames; two-hand frames 2196
  (lead hand hold + partner hand where visible).

## Jiggle proxy (labelled proxy only, never true tissue movement)
- Mask-width oscillation (median / IQR, normalised units, never cm):
- hip_width_mask_norm: n=1907, median 0.5587, IQR 0.0915
- waist_width_mask_norm: n=1976, median 0.5235, IQR 0.0728
- shoulder_width_mask_norm: n=2252, median 0.4765, IQR 0.0587
- chest_width_mask_norm: n=1976, median 0.5141, IQR 0.0587

## Limits
- No retarget claimed (CSVs are not playable clips). No cm measurements.
  No ARKit/Rokoko claims. No tongue column invented. Nothing pushed,
  nothing landed, no live file touched.
- 240p source resolution limits face-mesh precision; reported as a limit,
  not hidden.
