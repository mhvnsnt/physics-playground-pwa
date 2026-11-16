# 60 fps video-watch pipeline (staged doc, proven on synthetic clip)
- Step 1: `yt-dlp -F <URL>` — confirm a real 60 (or 59.94) fps format exists; if none, stop. A 30 fps source tracked at fps=60 only duplicates frames.
- Step 2: Download H.264-preferred 60 fps: `yt-dlp -f "bestvideo[height<=1080][fps=60][vcodec^=avc1]+bestaudio/bestvideo[fps=60]/best" --merge-output-format mp4 <URL>`.
- Step 3: Normalise to H.264 CFR before tracking (AV1 + OpenCV returned 0 frames on video 134; convert first): `ffmpeg -i in.mp4 -vf fps=60 -c:v libx264 out-h264.mp4`.
- Step 4: Extract every frame: `ffmpeg -i out-h264.mp4 -vf fps=60 -frame_pts true frames/frame_%06d.png`.
- Step 5: Track one MediaPipe result per frame keyed by frame index + PTS; mark gaps, never fill them.
- Verify every clip: ffprobe rate = 60/1, frame count = duration x 60 (±2), AND a duplication check (no systematic every-second-frame duplicates).
- Proof on file: ~/workspace/deep-research-work/proof60/PROOF.md — synthetic 640x360 60 fps 5 s clip: ffprobe 60/1, 300 frames, extraction returned exactly 300 PNGs.
- Limits: MediaPipe gives landmarks, not a rig; face = 478 landmarks + 52 blendshapes (off by default); MediaPipe 52 blendshapes != ARKit 52 (includes _neutral, lacks tongueOut); gaze is iris-geometry estimation; monocular video cannot give cm depth without an in-shot calibration object; not-visible stays empty.
