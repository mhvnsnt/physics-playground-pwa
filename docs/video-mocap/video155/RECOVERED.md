# Video 155 — FAILED → RECOVERED

- Share: https://www.facebook.com/share/v/19xjrmudgC/
- Canonical reel: https://www.facebook.com/reel/1163742515790188/
- Original failure (2026-11-04, 9-new-links batch): yt-dlp "Cannot parse data"
  on ALL three forms (share, reel, mobile-watch), no login/cookie/browser.
  Recorded in FAILED.md (kept below, not deleted).
- Recovery route: FDown.vn public link box via the live browser (parent's
  browser job, the route authorised by Jay for all struggling videos).
  FDown's button said "720P HD" but the delivered file is actually
  1080×1920 — actual pixels recorded everywhere, never the label.
- Recovered file: browser-download-20261104T231134.161717365Z-4-FDown.vn_Tai_video_Facebook_720p__HD__d14f.mp4
  in ~/workspace/browser_downloads/sess-2295507558/
- Copied to: v155.mp4 in this folder (no verified mp4 existed here before;
  the folder previously held only FAILED.md plus the three MediaPipe model
  files). SHA-256 verified identical after copy:
  9bb0ed9b8c70513d4dee860004431802019766a10529abf2c09901a0e5491692
- Original: AV1, 1080×1920, 69,876,685 B, 127.133 s.
- Container frame rate reads 120/1 and nb_frames = 15,256, so the true
  source rate by the stream method (avg_frame_rate / frame count) is
  120 fps (15,256 / 127.133 = 120.0). Tracking runs at 120 fps.
  Note: consecutive-frame differences in the first 240 frames alternate
  large/small (means ~7.5 / ~4.0), consistent with upsampled/interpolated
  motion rather than native 120 fps capture — recorded as an observation,
  not used to change the tracked rate.
- OpenCV reads 0 frames from this AV1 file on this VM (verified: opened
  True, 0 frames read in 20 attempts, AV1 decoder errors), so tracking runs
  on the H.264 working copy v155-h264.mp4 (720×1280, 120 fps, 15,256
  frames, 38 MB). Mask pixel widths in the CSVs are on the 720 px frame;
  normalised widths are unaffected.
- Private-video tool: NOT used. This video was public via FDown's normal
  link box.
