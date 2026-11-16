# Video 155 — mocap report (TRACKED, FDown recovery)

## Source

- Share: https://www.facebook.com/share/v/19xjrmudgC/
- Canonical reel: https://www.facebook.com/reel/1163742515790188/
- Reel ID: 1163742515790188
- Original failure: yt-dlp "Cannot parse data" on share, reel, and
  mobile-watch forms — see FAILED.md (kept) and RECOVERED.md.
- Recovery: FDown.vn public link box via the live browser. FDown's button
  said "720P HD" but the delivered file is actually 1080×1920 — actual
  pixels recorded everywhere, never the label. Private-video tool NOT used.
- Original file: AV1, 1080×1920, 69,876,685 B, 127.133 s,
  SHA-256 9bb0ed9b8c70513d4dee860004431802019766a10529abf2c09901a0e5491692
  (copied to v155.mp4, hash verified identical after copy).
- Owner / caption: NOT recorded. The FDown browser job did not capture the
  reel's owner name or caption text, and none is invented here.
- True frame rate: 120 fps by the stream method — container avg_frame_rate
  120/1, 15,256 frames / 127.133 s = 120.0. Tracking runs at 120 fps.
  Observation only: consecutive-frame differences in the first 240 frames
  alternate large/small (means ~7.5 / ~4.0), consistent with
  upsampled/interpolated motion rather than native 120 fps capture. That
  observation does not change the tracked rate, but fast motion in this
  file should be read as interpolated, not as 120 distinct captured poses.
- Working copy: OpenCV reads 0 frames from the AV1 original on this VM, so
  tracking runs on v155-h264.mp4 (H.264, 720×1280, 120 fps, 15,256 frames,
  38 MB). Mask pixel widths in the CSVs are on the 720 px frame;
  normalised widths are unaffected.
- Tracker: track155.py (MediaPipe Pose 33 landmarks, Face Mesh 478 +
  52 blendshapes, eyes/lips table, Hands 2×21, silhouette + body
  parameters). Run in 4 chunks + a 256-frame resume after two VM/service
  restarts killed the runner (chunk 1 first attempt died at frame 2000
  with no output; the restarted run writes checkpoints every 500 frames,
  and chunk 4 was finished from its frame-14999 checkpoint). Merged CSVs
  verified: 15,256 rows each, frames 0–15255 contiguous, zero breaks.

## What the video shows (plain language)

A gym posing / fitness montage: a series of short clips of women posing,
stretching, and training in gyms, cut together. Different outfits and
settings across the cuts — do NOT treat it as one person or one continuous
motion. A man appears at the edge or behind in a few clips; tracking is
lead-subject-only (the woman) in every segment. No poke, press, or dent
appears anywhere. No segment is a walk cycle, a dance routine, or a
face close-up. The most motion-useful clips are the barbell squat (seg 4),
the jump-rope clip (seg 5), the agility-ladder drill (seg 12), the
medicine-ball lift (seg 14), and the posing turns (segs 1, 2, 9, 19) —
each usable only as its own short motion, per segment.

## Per-track frame counts (of 15,256 frames)

- Pose detected: 15,032 (98.5%)
- Silhouette mask detected: 15,180 (99.5%)
- Face mesh detected: 840 (5.5%) — most of the reel is back views and
  full-body shots, so face data is thin. Face medians below cover only
  those 840 frames.
- Face blendshapes detected: 840 (same 840 frames)
- Eyes/lips table: 840 rows with values (same 840 frames)
- Hands: 9,453 frames with at least one hand (4,842 one hand, 4,611 two
  hands). Left-hand label appears in 6,718 frames, right-hand label in
  5,834 frames (a frame can carry both labels).
- Per chunk: c1 (0–3814) pose 3,813 / face 478 / hands 2,205;
  c2 (3814–7628) pose 3,782 / face 311 / hands 2,653;
  c3 (7628–11442) pose 3,812 / face 0 / hands 2,263;
  c4 (11442–15256) pose 3,625 / face 51 / hands 2,332.
  Chunk 3's zero face frames are real: that stretch is back views and
  side views with no visible face. Chunk 4's 51 face frames all sit in
  segment 18 (dark jumpsuit, frontal posing).
- Per-segment counts: see v155_segments_counts.json. Segments 1, 2, 9,
  and 18 carry nearly all the face frames (291, 187, 281, 51); every other
  segment has 30 or fewer, most have zero.

## Body-parameter medians — honesty rules

- Units are normalised (0–1 of frame) or pixels on the 720×1280 working
  copy. NEVER centimetres. Pixel widths depend on camera distance, so a
  close-up segment (seg 1) reads wider in pixels than a far segment
  without anyone being bigger — compare normalised widths, not pixels,
  and never compare across segments as if they were one person.
- Whole-file medians mix many different subjects/outfits. They describe
  the FILE, not a person, and must never be quoted as anyone's
  measurements. Per-segment medians are the honest unit; see
  v155_segments_body_medians.json for the full per-segment table.
- Whole-file medians over pose-detected frames (n = 15,032 unless noted):
  shoulder width 0.1981 normalised (228 px, n = 15,026);
  hip width 0.1269 normalised (234 px, n = 15,026);
  chest width 0.3667 normalised (264 px, n = 15,026);
  waist width 0.3375 normalised (243 px, n = 15,026);
  thigh width 0.3222 normalised (232 px, n = 12,688);
  calf width 0.2597 normalised (187 px, n = 11,954);
  thigh gap median 0 px (n = 12,688 — most frames show no gap).
  Estimated circumferences in the CSVs are pixel estimates (shoulder
  716 px, hip 735 px, chest 829 px, waist 763 px, thigh 729 px,
  calf 588 px), NOT body measurements.
- Segment 8 warning: it is a GROUP shot (woman + UCLA man side by side)
  and its silhouette mask spans both people — its mask medians
  (shoulder ~581 px, hip ~591 px, thigh gap ~177 px) measure the PAIR,
  not the woman. Do not use segment 8 mask widths as a person's widths.
  The same caution applies in lesser degree to the group-background
  segments 12, 14, and 15.
- Buttock fields NOT MEASURED: buttock_lobes_visible,
  buttock_crack_line_present, and buttock_view contain placeholder text
  ("TO BE SET FROM FRAME CHECKS") on all 15,256 rows. No per-frame
  buttock observation was recorded by this tracker run, and no buttock
  numbers are claimed.
- NOT VISIBLE / NOT MEASURABLE: face data is absent (empty values, never
  filled) on 14,416 frames; hand data is absent on 5,803 frames; thigh
  and calf widths are absent wherever the mask did not cover them
  (see n values above). Gaps are never filled or interpolated.

## Face medians (over the 840 face-detected frames only)

- Eye open: left 0.1494, right 0.1650
- Jaw open: 0.0111 (mouths mostly closed; this reel has no talking
  close-up)
- Mouth width 0.0771, mouth open ratio 0.1526
- Smile: left −0.0016, right −0.0007 (essentially neutral); MediaPipe
  smile blendshapes mouthSmileLeft 0.2804 / mouthSmileRight 0.2798
- Lip pucker ratio 6.554 (file's own ratio scale, not 0–1);
  mouthPucker blendshape 0.0205
- Eye blink blendshapes: left 0.3502, right 0.2966 (medians over
  face-detected frames — blink timing comes from these tracked
  channels, not invented timing)
- Brow inner up 0.2370
- No tongue channel exists in this tracker (MediaPipe blendshapes have
  no tongue value, and no tongue column is claimed).

## Gameplay lesson (only what is visible)

- Usable per segment, never as one motion: squat (seg 4), jump-rope
  handling (seg 5), ladder footwork (seg 12), medicine-ball lift
  (seg 14), posing turns and hand-on-hips stances (segs 1, 2, 9, 16,
  18, 19), bottle-drink idle (seg 11), arm stretch (seg 6).
- Group segments (8, 12, 14, 15) give lead-female motion only; the men
  are background and have no tracks.
- Face data is too thin (5.5% of frames, no segment over 291 frames)
  to drive a face performance from this reel; use it only as
  reference for neutral-to-mild expressions in the frontal posing
  segments.
- No contact, poke, or press motion exists in this reel, so nothing
  here teaches deformation or touch response.

## What is NOT claimed

- No retarget to any model. No centimetre measurements. No ARKit,
  Rokoko, or face-suit data — all tracks are MediaPipe 2D estimates
  from the video. No owner or caption (not recorded, not invented).
- Segment boundaries marked "~" are approximate (2 s sample brackets);
  the scene-cut list above gives the exact detected cuts.

## Files in this folder

- v155.mp4 (original AV1 copy), v155-h264.mp4 (tracking working copy)
- v155_pose.csv, v155_face_mesh.csv, v155_face_blendshapes.csv,
  v155_eyes_lips.csv, v155_hands.csv, v155_body_params.csv (merged,
  15,256 rows each) + per-chunk CSVs (c1, c2, c3, c4 checkpoint, c4b)
- track155.py (tracker, checkpointing every 500 frames)
- REPORT.md (this file), SEGMENTS.md (corrected 19-segment map),
  v155_motion_notes.json, v155_stats.json,
  v155_segments_counts.json, v155_segments_body_medians.json
- FAILED.md (original failure, kept), RECOVERED.md (recovery note)
- every2s/ (64 sample frames), seg18_t102s/104s/105s/1055s.jpg
  (segment 17/18 correction check frames)
- INDEX-UPDATE.md (master-index change, held here because sibling
  jobs write the index concurrently — parent to apply)
