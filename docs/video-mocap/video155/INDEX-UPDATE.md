# Video 155 — master-index update (HELD HERE, not written to the master index)

Reason held: sibling jobs write ~/workspace/mocap-library/MASTER-INDEX.json/.md
concurrently. To avoid clobbering their entries, this change is recorded
here for the parent to apply when the index is quiet.

## Change needed

- Video 155: FAILED → TRACKED.
- Share: https://www.facebook.com/share/v/19xjrmudgC/
- Canonical reel: https://www.facebook.com/reel/1163742515790188/
- Reel ID: 1163742515790188
- Owner: NOT RECORDED (not invented). Caption: NOT RECORDED (not invented).
- Original: AV1, 1080×1920, 69,876,685 B, 127.133 s,
  SHA-256 9bb0ed9b8c70513d4dee860004431802019766a10529abf2c09901a0e5491692
- True fps: 120 (stream method: avg_frame_rate 120/1, 15,256 frames).
  Frames: 15,256. Tracked on H.264 working copy (720×1280) because OpenCV
  reads 0 frames from AV1 on this VM.
- Tracks: pose 15,032/15,256; face mesh 840; blendshapes 840; eyes/lips 840;
  hands ≥1 hand on 9,453 frames.
- Segments: 19 (corrected map in SEGMENTS.md; first draft's standalone
  empty-gym segment was wrong — the empty bit is a sub-second pan-away
  inside segment 17, proven by frame checks at 102/104/105/105.5 s).
- Recovery: FDown.vn public link box after yt-dlp "Cannot parse data" on
  all forms. FDown button said "720P HD"; actual pixels 1080×1920.
- Folder: ~/workspace/video-mocap/video155/ — REPORT.md, SEGMENTS.md,
  v155_motion_notes.json, 6 merged CSVs (15,256 rows each), track155.py,
  FAILED.md (kept), RECOVERED.md.
- No retarget, no cm, no ARKit/Rokoko claims.
- No poke/press/dent in this video.

## Totals effect (parent to recompute from folders, never from the totals line alone)

- One video moves FAILED → TRACKED: tracked +1, failed −1 versus
  whatever the index holds when this is applied. Do NOT apply the
  pre-155 totals (172 videos / 118 tracked / 54 failed, asserted after
  video 153) — recompute from folders at apply time, since videos 171,
  163–166, 250, and sibling-batch entries may land first.
