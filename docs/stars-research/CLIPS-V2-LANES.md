# Stars v2 lanes — tracked clips (finish pass, 2026-11-05)

Staged only. Nothing landed. Adults only. System-level technical
language only (timing, posture, rhythm, hold/release, proxies).
No porn video links in this file. No clip is attributed to a named
performer — sources are described by kind only. No cm, no mass
from pixels, no tongue column invented. Not-visible is recorded,
never invented; occlusion is never filled. Lead-subject-only for
group framings; partner timing is a separate track, never averaged.

Tracker (all clips): MediaPipe Tasks — pose 33, face mesh 478 +
52 blendshapes, eyes/lips derived table, hands 2x21, selfie mask +
body parameters. Venv python + `LD_LIBRARY_PATH=~/workspace/video-mocap/lib`.
All sources already H.264 — no AV1 working copy was needed for any
clip in this pass.

Status key: TRACKED = 6 CSVs on disk with a REPORT behind them.
EXCERPT-TRACKED = only the stated 60 s excerpt was tracked, never
the full length. WINDOW-TRACKED = only the stated frame window was
tracked. NOT TRACKED = the stated frames were not tracked at all.

## 407 — gaping — EXCERPT-TRACKED

- Lane: gaping (v2 §3A / vertical §2). Source kind: Pornhub public
  free video, verified-uploader library.
- Files: `~/workspace/video-mocap/video407/v407-excerpt.mp4` (60 s
  excerpt, 127.4–187.4 s of a 637 s source, 854x480, 30 fps) +
  `vpose.csv`, `vface_mesh.csv`, `vface_blendshapes.csv`,
  `veyes_lips.csv`, `vhands.csv`, `vbody_params.csv` (note: this
  lane's tracker writes `v*.csv`, not `v407_*.csv`).
  Overlay: `overlays/v407_overlay.mp4` + stills f0000, f0899.
  REPORT: `video407/REPORT.md`, notes `video407_motion_notes.json`.
- Coverage (every frame, 1799 rows): pose 1145/1799; face mesh 1/1799;
  blendshapes 1/1799; eyes/lips 1/1799; hands 1291/1799 (1283
  one-hand, 8 two-hand); body params 1799 rows, mask detected
  1799/1799. Scene cuts: none — one continuous take.
- Rhythm / timing: rear close-up hold framing for the whole excerpt.
  Pose drops where the subject leaves the pose tracker's framing;
  the hand track holds (72% of rows) while pose holds 64% — this is
  a hand-led rear track, not a face track. No aperture episode CSV
  exists for this clip (aperture episodes are 428's, below).
- Face peaks: NONE claimable. The single detected face frame is
  frame 0 only (jawOpen 0.87 @f0, single-frame read). No sustained
  face peak exists in this excerpt — do not present the frame-0
  read as a held peak.
- Jiggle proxy (2D mask widths only, never tissue): shoulder width
  n=596, median 0.9766, IQR 17.98% of median.
- Limits: face ~0 by framing (rear close-up). Full source NOT
  tracked — excerpt only. The full file `v407.mp4` (64,202,052 B
  per the summary) is ABSENT on disk; only the excerpt survives
  (see index-update: byte-identical copy exists as `video433/v433.mp4`;
  no re-download was done, recovery is a parent decision).

## 408 — squirting — EXCERPT-TRACKED

- Lane: squirting (v2 §3B / vertical §3, sub-variant 3-1
  single-episode solo first). Source kind: Pornhub public free
  video, verified-uploader library.
- Files: `~/workspace/video-mocap/video408/v408-excerpt.mp4` (60 s
  excerpt, 125–185 s of a 625 s source, 1280x720, 30 fps) +
  `v408.mp4` (full source retained) + 6 `v*.csv` tracks.
  Overlay: `overlays/v408_overlay.mp4` + stills f0000, f0001, f0003,
  f0855. REPORT: `video408/REPORT.md`, notes
  `video408_motion_notes.json`.
- Coverage (every frame, 1711 rows): pose 1472/1711; face mesh 5/1711;
  blendshapes 5/1711; eyes/lips 5/1711; hands 995/1711 (554 one-hand,
  441 two-hand); body params 1711 rows, mask detected 1621/1711.
  Scene cuts: [1, 2] — start-boundary artifact at the excerpt cut;
  frames 3–1710 are one continuous take.
- Rhythm / timing: body-led episode. Hip/arch oscillation is the
  readable signal: mask-width IQRs are high across all four widths
  (hip 75.1%, shoulder 72.2%, waist 62.6%, chest 68.8% of median) —
  a 2D proxy only, never tissue displacement. Hand phase is strong
  (58% of rows, 441 two-hand rows) — the toy/hand trigger channel
  for sub-variant 3-4 is present in the track, not just the body.
- Face peaks: effectively none. Only 5 detected face frames
  (frames 0–4): mouthSmile 0.81/0.86, eyeBlink 0.67/0.76,
  browInnerUp 0.56, jawOpen max 0.016 — no jaw opening was measured
  in the detected frames. Do not present a face peak for this clip.
- Limits: face ~0 by framing for 1706 of 1711 rows. Fluid is a sim
  parameter, never a tracked channel. Full source NOT tracked —
  excerpt only; multi-episode (3-2), paired (3-3), and
  arch-dominant (3-5) sub-variants are not covered by this excerpt.

## 409 — urine drinking / watersports — EXCERPT-TRACKED

- Lane: urine drinking / watersports (v2 §3C / vertical §4,
  drinking variant 4-3 first priority). Source kind: Pornhub public
  free video, verified-uploader library.
- Files: `~/workspace/video-mocap/video409/v409-excerpt.mp4` (60 s
  excerpt, 94.5–154.5 s of a 472 s source, 1280x720, 30 fps) +
  `v409.mp4` (full source retained) + 6 `v*.csv` tracks.
  Overlay: `overlays/v409_overlay.mp4` + stills f0047, f0166, f0573,
  f0901. REPORT: `video409/REPORT.md`, notes
  `video409_motion_notes.json`.
- Coverage (every frame, 1802 rows): pose 1679/1802; face mesh
  1304/1802; blendshapes 1304/1802; eyes/lips 1304/1802; hands
  353/1802 (296 one-hand, 57 two-hand); body params 1802 rows, mask
  detected 1802/1802. Scene cuts: [1–13] — start-boundary artifact
  at the excerpt cut; frames 14–1801 are one continuous take.
- Rhythm / timing: face-led excerpt. The face track carries the
  lane (72% of rows) while the hand track is light (20%) — the
  mouth/face channel sequence (jaw/lip/head-pitch phases) is the
  readable timing, not hand phase. Posture is a near-static hold
  during the excerpt.
- Face peaks (blendshape maxima, detected frames only): mouthSmile
  0.981/0.978 @f588; browDownRight 0.925 @f572; eyeBlinkLeft 0.887
  @f166; eyeLookUpLeft 0.870 @f1147; browInnerUp 0.854 @f59; jawOpen
  0.301 @f47. CheekPuff max 0.0012 — the cheek channel is dead, as
  everywhere; cheek inflation/hollow in the drinking variant stays
  OWED, never read from cheekPuff.
- Jiggle proxy (2D mask widths only): chest width IQR 134.5% of
  median, waist 116.2%, shoulder 77.3%, hip 40.9% — high values are
  framing-driven across the excerpt (framing changes, not tissue),
  and are reported as such, not as body motion.
- Limits: no tongue column exists — any visible mouth interior is
  NOT in any CSV. Stream start/stop/duration and swallow timing
  are hand-keyed timing events, not body channels. Full source NOT
  tracked — excerpt only. Golden-shower receiving (4-1), giving
  (4-2), solo wetting/hold (4-4), and group (4-5) are not covered
  by this excerpt.

## 428 — gaping — TRACKED (full video)

- Lane: gaping (Acts-25 lane 4; v2 §3A / vertical §2, held-gap
  2A-1 first). Source kind: Pornhub public free video.
- Files: `~/workspace/video-mocap/video428/v428.mp4` (full video,
  123.2 s, 1920x1080, 30 fps, 3695 frames) + `v428_*.csv` (6 tracks)
  + `v428_aperture.csv` (hand-labelled ordinal aperture episodes)
  + `segments_labeled.json` (12 segments).
  Overlay: `overlays/v428_overlay.mp4` + stills f0122, f0736, f0900,
  f0982, f1944, f2400. REPORT: `video428/REPORT.md`.
  (Tracked by the sibling lane-4 worker; this file records the
  result from disk.)
- Coverage (every frame, 3695 rows): pose 3405/3695; face mesh
  1900/3695; blendshapes 1900/3695; eyes/lips 1900/3695; hands
  1524/3695 (1273 one-hand, 251 two-hand); body params 3695 rows,
  mask detected 3647/3695.
- Rhythm / timing: four aperture hold episodes, ordinal proxy only
  (0 not visible, 1 partial, 2 wide hold), peaks at f900 (E1),
  f1220 (E2), f1944 (E3), f2400 (E4, widest hold peak). Ramp →
  hold (2+ s plateaus) → release, where release = the aperture
  leaves frame / framing changes to frontal/face; no continuous
  width measurement exists and no closure is measured from these
  framings. Framings cycle seated frontal → rear close-up →
  reclined frontal → face close; intro card frames 0–94 are
  non-person. Jiggle (FFT proxies, normalised units only):
  hips-vertical amp 0.949 @ 0.009 Hz (slow drift, not a cycle),
  hips-horizontal 0.236, hip width 0.174; volume proxy mean 0.505
  (relative index only, never litres/cm/kg).
- Face peaks: eyeLookUpLeft 0.999 @f2376; mouthPucker 0.998 @f216;
  eyeLookUpRight 0.994 @f2040; browInnerUp 0.993 @f2579; browDownLeft
  0.973 @f2668; eyeBlinkLeft 0.971 @f2662; jawOpen 0.925 @f736.
- Limits: aperture is an ordinal proxy, never a measurement. The
  first tracker run died in the runtime restart (frame 2640 of
  3695); the rerun completed the full video. Nothing beyond the
  123 s video exists to track.

## 429 — gaping — WINDOW-TRACKED

- Lane: gaping (Acts-25 lane 4; held-gap 2A-1). Source kind:
  Pornhub public free video.
- Files: `~/workspace/video-mocap/video429/v429.mp4` (full source,
  433.4 s, 1280x720, 30 fps, 13002 frames) — tracked window frames
  10800–13002 (360.0–433.4 s) only + `v429_*.csv` (6 tracks, 2202
  rows each) + `v429_jiggle_volume.json`.
  Overlay: `overlays/v429_overlay.mp4` (stills pending the sibling
  lane-4 overlay run). REPORT: `video429/REPORT.md`.
- Coverage (every frame in the window, 2202 rows): pose 2041/2202;
  face mesh 32/2202; blendshapes 32/2202; eyes/lips 32/2202; hands
  459/2202 (339 one-hand, 120 two-hand); body params 2202 rows.
- Rhythm / timing: final gaping episode — close-up + rear
  hold/display after toy use. Aperture episode E1 f12150–13002
  (405.0–433.4 s), wide hold display, peak f12150; the hold
  continues to the end of the video — NO release and NO closure is
  observed inside the window. Frames 10800–12149 are toy-engaged
  (frontal kneeling, frontal close-up, rear view), aperture not in
  free display. Jiggle (FFT proxies): hips-vertical amp 0.119 @
  0.015 Hz, hip width 0.178, chest width 0.204; volume proxy mean
  0.225 (relative index only).
- Face peaks (32 detected frames only — rear framing for most of
  the window): browDownLeft 0.955 @f12077; mouthPucker 0.941
  @f12047; eyeLookUpLeft 0.876 @f12547; eyeLookUpRight 0.853
  @f12547; browDownRight 0.756 @f12075; eyeBlinkRight 0.681 @f12076.
  JawOpen max 0.073 — no jaw opening was measured in the window.
- Limits: frames 0–10799 (prep/toy handling) are NOT TRACKED,
  owed as follow-up. Face ~0 for 2170 of 2202 rows — do not present
  a face peak for this window beyond the 32 detected frames.

## 431 — gaping — WINDOW-TRACKED

- Lane: gaping (Acts-25 lane 4; held-gap 2A-1). Source kind:
  Pornhub public free video.
- Files: `~/workspace/video-mocap/video431/v431.mp4` (full source,
  563.4 s, 1280x720, 29.97 fps, 16885 frames) — tracked window
  frames 450–3600 (15.0–120.1 s) only + `v431_*.csv` (6 tracks,
  3150 rows each) + `v431_jiggle_volume.json` +
  `v431_aperture.csv`. Overlay: pending the sibling lane-4 overlay
  run (in progress at write time). REPORT: not yet written (sibling
  finish step).
- Coverage (every frame in the window, 3150 rows): pose 2008/3150;
  face mesh 385/3150; blendshapes 385/3150; eyes/lips 385/3150;
  hands 1332/3150 (1104 one-hand, 228 two-hand); body params 3150
  rows, mask detected 2913/3150.
- Rhythm / timing: opening gaping sequence — rear close-up hold
  display with face/lounge shots between; peak wide hold ~f3600
  (window end). Jiggle (FFT proxies): hips-vertical amp 0.725 @
  0.015 Hz, hips-horizontal 0.662 @ 0.060 Hz, hip width 0.201;
  volume proxy mean 0.520 (relative index only).
- Face peaks (385 detected frames): eyeLookUpLeft 0.997 @f2225;
  eyeBlinkLeft 0.973 @f2225; browDownRight 0.946 @f3090;
  mouthSmileRight 0.901 @f3433; browInnerUp 0.895 @f917; jawOpen
  0.893 @f2225. Peaks cluster at f2225 (t≈74 s, absolute frame
  2225) and late in the window.
- Limits: frames 0–449 (intro) and 3601–16884 (remainder) are NOT
  TRACKED, owed as follow-up. Pose holds only 64% of window rows
  (occlusion/framing gaps, never filled).

## 432 — gaping — WINDOW-TRACKED

- Lane: gaping (Acts-25 lane 4; held-gap 2A-1). Source kind:
  Pornhub public free video.
- Files: `~/workspace/video-mocap/video432/v432.mp4` (full source,
  621.8 s, 1290x720, 30 fps, 18655 frames) — tracked window frames
  450–3600 (15.0–120.0 s) only + `v432_*.csv` (6 tracks, 3150 rows
  each) + `v432_jiggle_volume.json`. Window defined in this pass
  from viewed samples (kitchen standing rear view, face 3/4
  visible, hand + plug framing; position change to floor kneeling
  at ~300 s is a segment boundary, excluded). Overlay: pending the
  sibling lane-4 overlay run. REPORT: not yet written (sibling
  finish step).
- Coverage (every frame in the window, 3150 rows): pose 2973/3150;
  face mesh 978/3150; blendshapes 978/3150; eyes/lips 978/3150;
  hands 1843/3150 (1631 one-hand, 212 two-hand); body params 3150
  rows, mask detected 3150/3150.
- Rhythm / timing: opening gaping sequence, kitchen standing rear
  view, face 3/4 visible through the window. Hand phase is the
  strongest channel here (58% of rows, mostly one-hand) — the
  hand-as-timing signal for the hold. Jiggle (FFT proxies):
  hips-vertical amp 0.077 @ 0.010 Hz (low — held posture, not a
  rhythm track), hip width 0.073; volume proxy mean 0.244
  (relative index only).
- Face peaks (978 detected frames): eyeLookUpLeft 0.993 @f2341;
  mouthPucker 0.991 @f897; eyeLookUpRight 0.980 @f2360; browInnerUp
  0.971 @f3467; browDownRight 0.942 @f1010; eyeBlinkRight 0.942
  @f2360.
- Limits: frames 0–449 (intro) and 3601–18654 (remainder, including
  the floor sequence) are NOT TRACKED, owed as follow-up. The
  window is a new definition in this pass (lane 4 had 432 queued
  after 431 with no window); the floor sequence is a separate
  segment unit, not claimed here.

## 430 — gaping — NOT TRACKED (no file)

- Lane: gaping (Acts-25 lane 4). No mp4 on disk — the download
  failed on 4 attempts (71% partial, then provider redirection /
  title-extraction failures, then HTTP 410/474). Retained:
  `v430_orig_failed.mp4.part` (84 MB) + `.ytdl` record only.
  Nothing can be tracked from a partial file. Replacement slot
  owed (a replacement viewkey was noted in `FAILED.md`; its
  download did not complete in this pass — the slot stays OWED).

## Not in this job (verified on disk, excluded)

- Video 397: Acts-25 lane 2 (sucking/oral, O-series), already
  tracked separately (75 s window, 6 CSVs, REPORT present). NOT a
  v2-lane clip; excluded from this file's counts.
- Videos 410–427 and 446–453: reserved numbers only — each folder
  holds a CLAIM.txt and nothing else. No video, no clip, nothing
  tracked, nothing owed beyond the reservation itself.
- Video 433/434: horizontal categories (fisting, deepthroat) —
  see `CLIPS-HORIZONTAL.md`, not here. Note: `video433/v433.mp4`
  is byte-identical to the v2 407 source file (same SHA-256);
  the same 637 s video is filed under two lanes with two different
  tracked segments (407 excerpt 127.4–187.4 s; 433 segment
  300–320 s). Recorded as a cataloguing fact, not resolved here.

## What this pass changes in the vertical doc

- Gaping (§2): held-gap timing now has TRACKED source segments —
  428 (full video, 4 hold episodes), 429 (final wide hold, no
  release in-window), 431 + 432 (opening hold sequences), 407
  (60 s excerpt, hand-led rear track, face ~0). Pulse/release
  (2A-2) and vaginal held/pulse (2A-3/2A-4) still have NO tracked
  segment — still OWED as clip kinds.
- Squirting (§3): single-episode solo (3-1) now has a TRACKED
  excerpt (408) — body-led, face ~0, hand phase present. The
  fluid event stays a hand-keyed timing mark, never a channel.
  Multi-episode (3-2), paired (3-3), toy-triggered (3-4), and
  arch-dominant (3-5) still OWED as clip kinds.
- Urine drinking / watersports (§4): drinking variant (4-3) now
  has a TRACKED excerpt (409) — face-led, 1304/1802 face rows.
  Receiving (4-1), giving (4-2), solo wetting/hold (4-4), and
  group (4-5) still OWED as clip kinds.
- Vomiting (§5B) and triple anal (§10) are untouched by this pass:
  vomiting stays OWED with NO confirmed performer, exactly as the
  vertical doc states it; triple anal stays OWED with performer
  UNCONFIRMED (Candela X entry stays WEAK, Adriana Chechik stays
  a stronger list-level candidate, still OWED).
